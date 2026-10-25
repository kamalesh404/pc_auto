from pc_auto.config import AppConfig


def test_default_config():
    cfg = AppConfig.load()
    assert cfg.log_level == "INFO"
    assert cfg.safe_execution.safe_mode is True
    assert cfg.safe_execution.max_timeout_seconds == 120


def test_env_override(monkeypatch):
    monkeypatch.setenv("PC_AUTO_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("PC_AUTO_MAX_TASK_TIMEOUT", "45")
    monkeypatch.setenv("PC_AUTO_SAFE_MODE", "false")

    cfg = AppConfig.load()
    assert cfg.log_level == "DEBUG"
    assert cfg.safe_execution.max_timeout_seconds == 45
    assert cfg.safe_execution.safe_mode is False
