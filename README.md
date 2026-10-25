<div align="center">

<img src="docs/assets/banner.svg" alt="pc_auto Project Banner" width="100%" />

# pc_auto

**A modular Python automation toolkit for real-time system diagnostics, process monitoring, and safe task execution with configurable boundary controls.**

[![CI](https://github.com/kamalesh404/pc_auto/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/kamalesh404/pc_auto/actions/workflows/ci.yml)
[![Python Version](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-3776AB?style=flat&logo=python&logoColor=white)](https://python.org/)
[![Code Style: Ruff](https://img.shields.io/badge/Code%20Style-Ruff-000000?style=flat&logo=ruff&logoColor=white)](https://github.com/astral-sh/ruff)
[![Testing: Pytest](https://img.shields.io/badge/Tests-Pytest%20(12%20passed)-0A9EDC?style=flat&logo=pytest&logoColor=white)](https://pytest.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat)](LICENSE)

[Architecture](#-architecture) · [Quick Start](#-quick-start) · [CLI Usage](#-cli-usage-reference) · [Safety Engine](#-safety--security-guardrails) · [Roadmap](#-roadmap)

</div>

---

## 📖 Overview

**`pc_auto`** provides developers and system administrators with a lightweight, dependable Python automation engine designed to inspect host system resources, monitor resource-intensive processes, and execute scheduled routine tasks within strict timeout and safety boundaries. 

Unlike unrestricted scripting approaches, `pc_auto` features built-in guardrails against destructive shell patterns, enforces strict sub-process execution deadlines, and records full audit trails for automated operations.

---

## ✨ Implemented Capabilities

- 📊 **Real-Time Telemetry:** Captures point-in-time snapshots of CPU load (logical & physical), virtual memory utilization, disk space, and OS environment.
- 🔍 **Process Watchdog:** Inspects running system processes and ranks top consumers by memory percentage or CPU time.
- 🛡️ **Safety Guardrail Engine:** Rejects commands matching destructive pattern signatures (e.g. recursive disk deletions or fork bombs) unless explicitly overridden.
- ⏱️ **Timeout Enforcement:** Kills runaway sub-processes automatically after configurable execution thresholds.
- 📜 **Audit History Logging:** Persists structured JSON execution records with status codes, execution durations, timestamps, and error traces.
- 🩺 **Environment Doctor:** Validates Python runtime compatibility, third-party libraries (`psutil`), and local configuration syntax with a single diagnostic command.

---

## 🏗️ Architecture

```
pc_auto/
├── .github/workflows/
│   └── ci.yml               # Multi-OS (Ubuntu, Windows) & Multi-Python (3.10-3.12) CI
├── docs/assets/             # Project architectural diagrams and banners
├── src/
│   └── pc_auto/
│       ├── __init__.py      # Package metadata & version
│       ├── cli.py           # Command-line entrypoint & command dispatchers
│       ├── config.py        # Configuration loading & environment overrides
│       ├── scheduler.py     # Task runner, history recording, & registry
│       ├── system.py        # Telemetry collection & process ranking (psutil)
│       └── tasks.py         # Subprocess execution engine & safety validator
├── tests/
│   ├── test_cli.py          # CLI integration and flag tests
│   ├── test_config.py       # Configuration and override tests
│   ├── test_system.py       # System metric accuracy tests
│   └── test_tasks.py        # Safety filtering and timeout tests
├── pyproject.toml           # Standard packaging & tool configurations (PEP 621)
├── requirements.txt         # Core runtime dependencies
├── requirements-dev.txt     # Test and lint dependencies
└── .env.example             # Configuration template
```

<div align="center">
  <img src="docs/assets/architecture.svg" alt="pc_auto System Architecture" width="100%" />
</div>

---

## 🚀 Quick Start

### System Requirements
- **Operating System:** Windows 10/11, Linux (Ubuntu/Debian/Fedora), or macOS.
- **Python:** Version 3.10 or newer.

### Installation

1. **Clone repository:**
   ```bash
   git clone https://github.com/kamalesh404/pc_auto.git
   cd pc_auto
   ```

2. **Create and activate virtual environment:**
   ```bash
   # Windows (PowerShell)
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

   # Linux / macOS
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install package in editable mode:**
   ```bash
   pip install -e ".[dev]"
   ```

4. **Verify installation:**
   ```bash
   pc-auto doctor
   ```

---

## 💻 CLI Usage Reference

### 1. System Health & Hardware Telemetry
Display current hardware metrics including CPU utilization, memory distribution, and storage:
```bash
pc-auto info
```

Include top memory-consuming processes:
```bash
pc-auto info --top-procs
```

Output raw machine-readable JSON for integrations:
```bash
pc-auto info --json
```

### 2. Environment Diagnostics
Check prerequisite libraries and runtime compatibility:
```bash
pc-auto doctor
```

### 3. Safe Task Execution
Run an ad-hoc command within a designated timeout window (e.g. 30 seconds):
```bash
pc-auto run -c "git status" --timeout 30
```

Execute a pre-defined task from `pc_auto_tasks.json`:
```bash
pc-auto run -t cleanup_cache
```

### 4. Task Audit History
Inspect the outcome of recently executed tasks:
```bash
pc-auto history --limit 10
```

---

## 🛡️ Safety & Security Guardrails

Automation tools require strict boundaries to prevent accidental system impairment. `pc_auto` incorporates several layers of defense:

1. **Destructive Signature Filtering:** Blocks known catastrophic command strings such as `rm -rf /` or recursive drive wipes.
2. **Deterministic Timeouts:** Every task executes under an explicit time limit (default: 120s), terminating hung child processes cleanly.
3. **Audit Trails:** Every execution writes command parameters, exit codes, durations, and output snapshots to local JSON history.
4. **Environment Isolation:** Secrets and configuration overrides are read from explicit environment variables or local ignored files.

---

## 🧪 Testing & Code Quality

The test suite validates configuration fallbacks, process monitoring, timeout enforcement, and CLI commands.

Run full test suite:
```bash
pytest -v
```

Run static analysis and style linting:
```bash
ruff check src tests
```

---

## 🗺️ Realistic Roadmap

- [x] Modern source package architecture (`src/pc_auto/`)
- [x] Cross-platform system telemetry and process ranking
- [x] Command execution engine with safety guardrails and timeout guards
- [x] Comprehensive 12-test suite with 100% pass rate
- [x] Multi-OS and multi-Python CI automation
- [ ] Add YAML task profile schema validation
- [ ] Add email / webhook notification dispatcher upon task failure
- [ ] Implement optional background daemon mode for cron-style execution

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
