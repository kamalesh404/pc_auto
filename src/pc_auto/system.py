"""System inspection and health metrics for pc_auto."""

from __future__ import annotations

import platform
import sys
from dataclasses import asdict, dataclass
from typing import Any, Dict, List

import psutil


@dataclass
class MemoryMetrics:
    total_mb: float
    available_mb: float
    used_mb: float
    percent: float


@dataclass
class DiskMetrics:
    total_gb: float
    used_gb: float
    free_gb: float
    percent: float


@dataclass
class SystemSnapshot:
    os_name: str
    os_version: str
    architecture: str
    python_version: str
    cpu_count_logical: int
    cpu_count_physical: int
    cpu_percent: float
    memory: MemoryMetrics
    disk: DiskMetrics
    boot_time_seconds: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def get_system_snapshot() -> SystemSnapshot:
    """Capture a point-in-time system telemetry snapshot."""
    vm = psutil.virtual_memory()
    mem = MemoryMetrics(
        total_mb=round(vm.total / (1024 * 1024), 2),
        available_mb=round(vm.available / (1024 * 1024), 2),
        used_mb=round(vm.used / (1024 * 1024), 2),
        percent=vm.percent,
    )

    try:
        # Check current working drive/mount
        du = psutil.disk_usage(".")
    except Exception:
        du = psutil.disk_usage("/")

    disk = DiskMetrics(
        total_gb=round(du.total / (1024 ** 3), 2),
        used_gb=round(du.used / (1024 ** 3), 2),
        free_gb=round(du.free / (1024 ** 3), 2),
        percent=du.percent,
    )

    return SystemSnapshot(
        os_name=platform.system(),
        os_version=platform.version(),
        architecture=platform.machine(),
        python_version=sys.version.split()[0],
        cpu_count_logical=psutil.cpu_count(logical=True) or 1,
        cpu_count_physical=psutil.cpu_count(logical=False) or 1,
        cpu_percent=psutil.cpu_percent(interval=0.1),
        memory=mem,
        disk=disk,
        boot_time_seconds=psutil.boot_time(),
    )


def list_top_processes(limit: int = 5, sort_by: str = "memory_percent") -> List[Dict[str, Any]]:
    """Retrieve top running processes by CPU or memory usage."""
    procs = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            info = p.info
            procs.append(info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if sort_by == "cpu_percent":
        procs.sort(key=lambda x: x.get("cpu_percent") or 0.0, reverse=True)
    else:
        procs.sort(key=lambda x: x.get("memory_percent") or 0.0, reverse=True)

    return procs[:limit]
