from pathlib import Path

from technical_inspection_lab.engine import run_inspection
from technical_inspection_lab.scenarios import get_scenario
from technical_inspection_lab.storage import list_history, save_report


def test_save_and_read_inspection_history(tmp_path: Path) -> None:
    database = tmp_path / "history" / "inspections.db"
    report = run_inspection(get_scenario("workstation"))

    record_id = save_report(report, database)
    history = list_history(database)

    assert record_id == 1
    assert len(history) == 1
    assert history[0][2] == "workstation"
    assert history[0][3:] == (3, 1)


def test_history_returns_newest_records_first(tmp_path: Path) -> None:
    database = tmp_path / "inspections.db"

    save_report(run_inspection(get_scenario("workstation")), database)
    save_report(run_inspection(get_scenario("network")), database)

    history = list_history(database, limit=1)

    assert len(history) == 1
    assert history[0][2] == "network"


def test_missing_database_returns_empty_history(tmp_path: Path) -> None:
    assert list_history(tmp_path / "missing.db") == []
