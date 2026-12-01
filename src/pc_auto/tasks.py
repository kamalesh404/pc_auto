"""Task definition and execution engine with safety guardrails."""

from __future__ import annotations

import subprocess
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional

from pc_auto.config import SafeExecutionConfig


class TaskExecutionError(Exception):
    """Raised when task execution fails or violates safety rules."""


@dataclass
class TaskResult:
    task_name: str
    command: str
    success: bool
    exit_code: int
    stdout: str
    stderr: str
    duration_seconds: float
    error_message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_name": self.task_name,
            "command": self.command,
            "success": self.success,
            "exit_code": self.exit_code,
            "stdout": self.stdout.strip(),
            "stderr": self.stderr.strip(),
            "duration_seconds": round(self.duration_seconds, 3),
            "error_message": self.error_message,
        }


def validate_safety(command_str: str, config: SafeExecutionConfig) -> None:
    """Validate that command does not contain dangerous destructive patterns."""
    if not config.safe_mode:
        return

    lower_cmd = command_str.lower()
    for blocked in config.blocked_patterns:
        if blocked.lower() in lower_cmd:
            raise TaskExecutionError(
                f"Command '{command_str}' rejected by safety guardrail: matches blocked pattern '{blocked}'"
            )


def run_command_task(
    task_name: str,
    command: str,
    config: Optional[SafeExecutionConfig] = None,
    timeout_seconds: Optional[int] = None,
    cwd: Optional[str] = None,
    dry_run: bool = False,
) -> TaskResult:
    """Execute a system task command with safety boundaries and timeout controls."""
    cfg = config or SafeExecutionConfig()
    timeout = timeout_seconds or cfg.max_timeout_seconds

    validate_safety(command, cfg)

    if dry_run:
        return TaskResult(
            task_name=task_name,
            command=command,
            success=True,
            exit_code=0,
            stdout="[dry-run] Command validated; execution skipped.",
            stderr="",
            duration_seconds=0.0,
        )

    start_time = time.monotonic()
    try:
        process = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=cwd,
        )
        duration = time.monotonic() - start_time
        success = process.returncode == 0
        return TaskResult(
            task_name=task_name,
            command=command,
            success=success,
            exit_code=process.returncode,
            stdout=process.stdout,
            stderr=process.stderr,
            duration_seconds=duration,
            error_message=None if success else f"Exited with returncode {process.returncode}",
        )
    except subprocess.TimeoutExpired as exc:
        duration = time.monotonic() - start_time
        return TaskResult(
            task_name=task_name,
            command=command,
            success=False,
            exit_code=-1,
            stdout=exc.stdout or "",
            stderr=exc.stderr or "Task timed out",
            duration_seconds=duration,
            error_message=f"Execution timed out after {timeout} seconds",
        )
    except Exception as exc:
        duration = time.monotonic() - start_time
        return TaskResult(
            task_name=task_name,
            command=command,
            success=False,
            exit_code=-1,
            stdout="",
            stderr=str(exc),
            duration_seconds=duration,
            error_message=str(exc),
        )
