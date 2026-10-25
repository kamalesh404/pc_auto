"""Configuration management for pc_auto with environment overrides and schema defaults."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict


@dataclass
class SafeExecutionConfig:
    max_timeout_seconds: int = 120
    safe_mode: bool = True
    allowed_commands: list[str] = field(default_factory=lambda: [
        "python", "git", "echo", "npm", "node", "dir", "ls", "pytest"
    ])
    blocked_patterns: list[str] = field(default_factory=lambda: [
        "rm -rf /", "format", "del /f /s /q c:", ":(){ :|:& };:"
    ])


@dataclass
class AppConfig:
    log_level: str = "INFO"
    safe_execution: SafeExecutionConfig = field(default_factory=SafeExecutionConfig)
    history_file: str = "pc_auto_history.json"
    tasks: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    @classmethod
    def load(cls, config_path: str | Path | None = None) -> AppConfig:
        cfg = cls()

        # Environment variable overrides
        if os.getenv("PC_AUTO_LOG_LEVEL"):
            cfg.log_level = os.environ["PC_AUTO_LOG_LEVEL"]
        if os.getenv("PC_AUTO_SAFE_MODE"):
            cfg.safe_execution.safe_mode = os.environ["PC_AUTO_SAFE_MODE"].lower() in ("true", "1", "yes")
        if os.getenv("PC_AUTO_MAX_TASK_TIMEOUT"):
            try:
                cfg.safe_execution.max_timeout_seconds = int(os.environ["PC_AUTO_MAX_TASK_TIMEOUT"])
            except ValueError:
                pass

        # Load from JSON file if provided or if default exists
        path = Path(config_path) if config_path else Path("pc_auto_tasks.json")
        if path.is_file():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    if "tasks" in data and isinstance(data["tasks"], dict):
                        cfg.tasks = data["tasks"]
                    if "log_level" in data:
                        cfg.log_level = str(data["log_level"])
                    if "safe_mode" in data:
                        cfg.safe_execution.safe_mode = bool(data["safe_mode"])
            except Exception:
                # Fallback to defaults on parse errors
                pass

        return cfg
