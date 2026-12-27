"""Execution engine for simulated inspections."""

from technical_inspection_lab.models import (
    CheckResult,
    CheckStatus,
    InspectionReport,
    InspectionScenario,
)


def run_inspection(scenario: InspectionScenario) -> InspectionReport:
    """Evaluate the predefined simulated observations in a scenario."""
    results = tuple(
        CheckResult(
            check_id=check.check_id,
            title=check.title,
            status=(
                CheckStatus.PASS
                if check.expected == check.observed
                else CheckStatus.FINDING
            ),
            expected=check.expected,
            observed=check.observed,
            severity=check.severity,
            description=check.description,
        )
        for check in scenario.checks
    )
    return InspectionReport(
        scenario_id=scenario.scenario_id,
        scenario_title=scenario.title,
        results=results,
    )