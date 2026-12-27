from technical_inspection_lab.engine import run_inspection
from technical_inspection_lab.markdown import render_markdown
from technical_inspection_lab.scenarios import get_scenario


def test_markdown_report_contains_simulation_notice() -> None:
    report = run_inspection(get_scenario("workstation"))
    output = render_markdown(report)

    assert "Учебная симуляция" in output
    assert "3" in output
    assert "1" in output
    assert "WS-002" in output


def test_markdown_report_contains_all_checks() -> None:
    report = run_inspection(get_scenario("network"))
    output = render_markdown(report)

    for result in report.results:
        assert result.check_id in output
