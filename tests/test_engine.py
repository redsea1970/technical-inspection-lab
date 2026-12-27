import pytest

from technical_inspection_lab.engine import run_inspection
from technical_inspection_lab.models import CheckStatus
from technical_inspection_lab.scenarios import get_scenario, list_scenarios


def test_all_builtin_scenarios_have_checks() -> None:
    assert len(list_scenarios()) == 3
    assert all(scenario.checks for scenario in list_scenarios())


def test_workstation_scenario_reports_one_finding() -> None:
    report = run_inspection(get_scenario("workstation"))

    assert report.passed_count == 3
    assert report.findings_count == 1
    assert report.results[1].status is CheckStatus.FINDING


def test_secure_room_scenario_reports_one_finding() -> None:
    report = run_inspection(get_scenario("secure-room"))

    assert report.passed_count == 2
    assert report.findings_count == 1


def test_unknown_scenario_raises_key_error() -> None:
    with pytest.raises(KeyError, match="Unknown scenario"):
        get_scenario("missing")