from pc_auto.system import get_system_snapshot, list_top_processes


def test_get_system_snapshot():
    snapshot = get_system_snapshot()
    assert snapshot.os_name != ""
    assert snapshot.cpu_count_logical >= 1
    assert snapshot.memory.total_mb > 0
    assert snapshot.disk.total_gb > 0

    as_dict = snapshot.to_dict()
    assert "cpu_percent" in as_dict
    assert "memory" in as_dict


def test_list_top_processes():
    procs = list_top_processes(limit=3)
    assert isinstance(procs, list)
    assert len(procs) <= 3
    if procs:
        assert "pid" in procs[0]
