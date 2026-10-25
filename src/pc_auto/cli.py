"""Command Line Interface for pc_auto."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from pc_auto import __version__
from pc_auto.config import AppConfig
from pc_auto.scheduler import TaskRunner
from pc_auto.system import get_system_snapshot, list_top_processes


def cmd_info(args: argparse.Namespace) -> int:
    """Display real-time system metrics and hardware telemetry."""
    snapshot = get_system_snapshot()
    if args.json:
        print(json.dumps(snapshot.to_dict(), indent=2))
        return 0

    print("=" * 55)
    print(f" pc_auto System Diagnostics (v{__version__})")
    print("=" * 55)
    print(f" OS:             {snapshot.os_name} {snapshot.os_version} ({snapshot.architecture})")
    print(f" Python:         {snapshot.python_version}")
    print(f" CPU Cores:      {snapshot.cpu_count_physical} physical, {snapshot.cpu_count_logical} logical")
    print(f" CPU Load:       {snapshot.cpu_percent}%")
    print(f" Memory (RAM):   {snapshot.memory.used_mb:,.0f} MB / {snapshot.memory.total_mb:,.0f} MB ({snapshot.memory.percent}%)")
    print(f" Disk Space:     {snapshot.disk.used_gb:,.1f} GB / {snapshot.disk.total_gb:,.1f} GB ({snapshot.disk.percent}% used)")
    print("-" * 55)

    if args.top_procs:
        print(" Top Running Processes by Memory:")
        for proc in list_top_processes(limit=5):
            name = proc.get("name") or "unknown"
            pid = proc.get("pid")
            mem = proc.get("memory_percent") or 0.0
            print(f"   • [{pid:>5}] {name:<25} ({mem:.1f}% RAM)")
        print("-" * 55)

    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    """Run environment health check and verify prerequisites."""
    print("Running pc_auto environment check...")
    errors = 0

    # Check Python version
    py_ver = sys.version_info
    if py_ver >= (3, 10):
        print(f"  ✓ Python version compatible: {py_ver.major}.{py_ver.minor}.{py_ver.micro}")
    else:
        print(f"  ✗ Python version {py_ver.major}.{py_ver.minor} is below required 3.10+")
        errors += 1

    # Check psutil
    try:
        import psutil
        print(f"  ✓ psutil available (version {psutil.__version__})")
    except ImportError:
        print("  ✗ psutil missing. Run 'pip install psutil'")
        errors += 1

    # Check config loading
    try:
        cfg = AppConfig.load()
        print(f"  ✓ Configuration loaded (Safe Mode: {cfg.safe_execution.safe_mode})")
    except Exception as e:
        print(f"  ✗ Failed to load configuration: {e}")
        errors += 1

    print("-" * 45)
    if errors == 0:
        print("All environment checks passed! pc_auto is ready.")
        return 0
    else:
        print(f"{errors} check(s) failed. Please resolve above issues.")
        return 1


def cmd_run(args: argparse.Namespace) -> int:
    """Execute a task by direct command or configured task name."""
    runner = TaskRunner()

    if args.task_name:
        try:
            print(f"Executing configured task: '{args.task_name}'...")
            result = runner.run_configured_task(args.task_name)
        except (KeyError, ValueError) as err:
            print(f"Error: {err}", file=sys.stderr)
            return 1
    elif args.command:
        print(f"Executing command: '{args.command}'...")
        result = runner.run_task(
            name=args.name or "ad-hoc",
            command=args.command,
            timeout_seconds=args.timeout,
        )
    else:
        print("Error: Specify either --task-name or --command", file=sys.stderr)
        return 1

    if result.success:
        print(f"✓ Task completed in {result.duration_seconds:.2f}s (Exit code: {result.exit_code})")
        if result.stdout:
            print(result.stdout)
        return 0
    else:
        print(f"✗ Task failed in {result.duration_seconds:.2f}s (Exit code: {result.exit_code})", file=sys.stderr)
        if result.error_message:
            print(f"Details: {result.error_message}", file=sys.stderr)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        return result.exit_code if result.exit_code != 0 else 1


def cmd_history(args: argparse.Namespace) -> int:
    """Show recent task execution history."""
    runner = TaskRunner()
    records = runner.get_history(limit=args.limit)

    if not records:
        print("No task history recorded yet.")
        return 0

    print(f"Last {len(records)} task executions:")
    print("-" * 70)
    for rec in records:
        status_sym = "✓" if rec.get("success") else "✗"
        ts = rec.get("timestamp", "")[:19]
        name = rec.get("task_name", "ad-hoc")
        dur = rec.get("duration_seconds", 0.0)
        print(f" {status_sym} [{ts}] {name:<20} ({dur:.2f}s) - {rec.get('command', '')[:30]}")
    print("-" * 70)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pc-auto",
        description="pc_auto — Python PC Automation Assistant & System Task Scheduler",
    )
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="subcommand", help="Available subcommands")

    # info
    p_info = subparsers.add_parser("info", help="Display system telemetry and hardware metrics")
    p_info.add_argument("--json", action="store_true", help="Output telemetry as formatted JSON")
    p_info.add_argument("--top-procs", action="store_true", help="Include top memory processes")
    p_info.set_defaults(func=cmd_info)

    # doctor
    p_doc = subparsers.add_parser("doctor", help="Check system prerequisites and dependencies")
    p_doc.set_defaults(func=cmd_doctor)

    # run
    p_run = subparsers.add_parser("run", help="Run an automation task with safety controls")
    p_run.add_argument("-t", "--task-name", help="Name of task in pc_auto_tasks.json")
    p_run.add_argument("-c", "--command", help="Ad-hoc shell command to execute")
    p_run.add_argument("-n", "--name", default="ad-hoc", help="Label for ad-hoc task")
    p_run.add_argument("--timeout", type=int, default=120, help="Max execution timeout in seconds")
    p_run.set_defaults(func=cmd_run)

    # history
    p_hist = subparsers.add_parser("history", help="View recent execution log history")
    p_hist.add_argument("--limit", type=int, default=10, help="Number of records to display")
    p_hist.set_defaults(func=cmd_history)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not hasattr(args, "func"):
        parser.print_help()
        return 0

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
