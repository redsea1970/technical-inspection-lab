import json
from pathlib import Path

import pytest

from technical_inspection_lab.cli import main


def test_cli_lists_scenarios(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr("sys.argv", ["inspection-lab", "list"])
    main()

    output = capsys.readouterr().out
    assert "workstation" in output
    assert "network" in output
    assert "secure-room" in output


def test_cli_runs_scenario_and_prints_json(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr("sys.argv", ["inspection-lab", "run", "workstation"])
    main()

    report = json.loads(capsys.readouterr().out)
    assert report["scenario_id"] == "workstation"
    assert report["passed_count"] == 3
    assert report["findings_count"] == 1
    assert report["simulation"] is True


def test_cli_saves_json_report(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    output = tmp_path / "nested" / "report.json"
    monkeypatch.setattr(
        "sys.argv",
        ["inspection-lab", "run", "network", "--output", str(output)],
    )
    main()

    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["scenario_id"] == "network"
    assert report["findings_count"] == 1
    assert "Report saved:" in capsys.readouterr().out


def test_cli_rejects_unknown_scenario(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.argv", ["inspection-lab", "run", "missing"])

    with pytest.raises(SystemExit) as error:
        main()

    assert error.value.code == 2

