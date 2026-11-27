"""Task scheduler and automation runner for pc_auto."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from pc_auto.config import AppConfig
from pc_auto.tasks import TaskResult, run_command_task


@dataclass
class ScheduledTask:
    name: str
    command: str
    interval_seconds: int
    last_run_timestamp: Optional[str] = None
    last_status: Optional[str] = None

    def is_due(self, now: Optional[datetime] = None) -> bool:
        """Return True when interval_seconds have elapsed since last_run_timestamp."""
        if not self.last_run_timestamp:
            return True
        current = now or datetime.now(timezone.utc)
        last_dt = datetime.fromisoformat(self.last_run_timestamp)
        if last_dt.tzinfo is None:
            last_dt = last_dt.replace(tzinfo=timezone.utc)
        return (current - last_dt).total_seconds() >= self.interval_seconds


class TaskRunner:
    """Manages automation task definitions, execution, and execution history."""

    def __init__(self, config: Optional[AppConfig] = None) -> None:
        self.config = config or AppConfig.load()
        self.history_path = Path(self.config.history_file)

    def run_task(self, name: str, command: str, timeout_seconds: Optional[int] = None) -> TaskResult:
        result = run_command_task(
            task_name=name,
            command=command,
            config=self.config.safe_execution,
            timeout_seconds=timeout_seconds,
        )
        self._record_history(result)
        return result

    def run_configured_task(self, task_name: str) -> TaskResult:
        if task_name not in self.config.tasks:
            raise KeyError(f"Task '{task_name}' not defined in configuration. Available: {list(self.config.tasks.keys())}")

        task_def = self.config.tasks[task_name]
        cmd = task_def.get("command")
        if not cmd:
            raise ValueError(f"Task '{task_name}' is missing required 'command' attribute.")

        timeout = task_def.get("timeout_seconds")
        return self.run_task(task_name, cmd, timeout_seconds=timeout)

    def _record_history(self, result: TaskResult) -> None:
        record = result.to_dict()
        record["timestamp"] = datetime.now(timezone.utc).isoformat()

        history: List[Dict[str, Any]] = []
        if self.history_path.is_file():
            try:
                with open(self.history_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        history = data
            except Exception:
                history = []

        history.append(record)
        # Keep last 100 history items
        history = history[-100:]

        try:
            with open(self.history_path, "w", encoding="utf-8") as f:
                json.dump(history, f, indent=2)
        except Exception:
            pass

    def get_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        if not self.history_path.is_file():
            return []
        try:
            with open(self.history_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data[-limit:] if isinstance(data, list) else []
        except Exception:
            return []

    def get_summary(self, limit: int = 50) -> Dict[str, Any]:
        """Compute execution summary statistics across recent task history."""
        entries = self.get_history(limit=limit)
        total = len(entries)
        succeeded = sum(1 for item in entries if item.get("success") is True)
        durations = [float(item.get("duration_seconds", 0.0)) for item in entries]
        avg_duration = round(sum(durations) / total, 3) if total else 0.0
        return {
            "total": total,
            "succeeded": succeeded,
            "failed": total - succeeded,
            "avg_duration_seconds": avg_duration,
        }
