from datetime import datetime, timedelta, timezone

from pc_auto.config import AppConfig
from pc_auto.scheduler import ScheduledTask, TaskRunner


def test_scheduled_task_is_due():
    now = datetime(2026, 11, 27, 12, 0, 0, tzinfo=timezone.utc)
    never_ran = ScheduledTask(name="lint", command="echo ok", interval_seconds=60)
    assert never_ran.is_due(now=now) is True

    recent = ScheduledTask(
        name="lint",
        command="echo ok",
        interval_seconds=60,
        last_run_timestamp=(now - timedelta(seconds=30)).isoformat(),
    )
    assert recent.is_due(now=now) is False

    elapsed = ScheduledTask(
        name="lint",
        command="echo ok",
        interval_seconds=60,
        last_run_timestamp=(now - timedelta(seconds=90)).isoformat(),
    )
    assert elapsed.is_due(now=now) is True


def test_task_runner_summary(tmp_path):
    history_file = tmp_path / "history.json"
    cfg = AppConfig(history_file=str(history_file))
    runner = TaskRunner(config=cfg)
    runner.run_task("ok_task", 'python -c "print(1)"')
    runner.run_task("fail_task", 'python -c "import sys; sys.exit(1)"')

    summary = runner.get_summary()
    assert summary["total"] == 2
    assert summary["succeeded"] == 1
    assert summary["failed"] == 1
    assert summary["avg_duration_seconds"] >= 0.0
