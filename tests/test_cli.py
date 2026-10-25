from pc_auto.cli import main


def test_cli_version(capsys):
    try:
        main(["--version"])
    except SystemExit as e:
        assert e.code == 0
    captured = capsys.readouterr()
    assert "pc-auto" in captured.out or "pc-auto" in captured.err


def test_cli_doctor(capsys):
    ret = main(["doctor"])
    assert ret == 0
    captured = capsys.readouterr()
    assert "environment checks passed" in captured.out.lower()


def test_cli_info_json(capsys):
    ret = main(["info", "--json"])
    assert ret == 0
    captured = capsys.readouterr()
    assert "cpu_percent" in captured.out


def test_cli_run_adhoc(capsys):
    ret = main(["run", "-c", "python -c \"print('cli_test_pass')\""])
    assert ret == 0
    captured = capsys.readouterr()
    assert "cli_test_pass" in captured.out
