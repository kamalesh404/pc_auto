import pytest

from pc_auto.config import SafeExecutionConfig
from pc_auto.tasks import TaskExecutionError, run_command_task, validate_safety


def test_validate_safety_allows_normal():
    cfg = SafeExecutionConfig(safe_mode=True)
    validate_safety("echo hello", cfg)


def test_validate_safety_blocks_destructive():
    cfg = SafeExecutionConfig(safe_mode=True)
    with pytest.raises(TaskExecutionError):
        validate_safety("rm -rf /", cfg)


def test_run_command_task_success():
    result = run_command_task(
        task_name="test_echo",
        command='python -c "print(\'pc_auto_ok\')"',
    )
    assert result.success is True
    assert result.exit_code == 0
    assert "pc_auto_ok" in result.stdout
    assert result.duration_seconds >= 0


def test_run_command_task_timeout():
    result = run_command_task(
        task_name="test_timeout",
        command='python -c "import time; time.sleep(2)"',
        timeout_seconds=1,
    )
    assert result.success is False
    assert "timed out" in result.error_message.lower()



def test_run_command_task_dry_run():
    result = run_command_task(
        task_name="dry_check",
        command="echo should_not_execute",
        dry_run=True,
    )
    assert result.success is True
    assert result.exit_code == 0
    assert "dry-run" in result.stdout.lower()

    with pytest.raises(TaskExecutionError):
        run_command_task(task_name="blocked_dry", command="rm -rf /", dry_run=True)
