"""Built-in educational inspection scenarios."""

from technical_inspection_lab.models import (
    CheckDefinition,
    InspectionScenario,
    Severity,
)

SCENARIOS: tuple[InspectionScenario, ...] = (
    InspectionScenario(
        scenario_id="workstation",
        title="Workstation security inspection",
        description="Simulated review of a workstation security baseline.",
        checks=(
            CheckDefinition(
                "WS-001", "Disk encryption", "enabled", "enabled",
                Severity.HIGH, "Verify that system disk encryption is enabled.",
            ),
            CheckDefinition(
                "WS-002", "Automatic screen lock", "enabled", "disabled",
                Severity.MEDIUM, "Check the automatic screen-lock setting.",
            ),
            CheckDefinition(
                "WS-003", "Endpoint protection", "active", "active",
                Severity.HIGH, "Check the simulated endpoint protection state.",
            ),
            CheckDefinition(
                "WS-004", "Local firewall", "enabled", "enabled",
                Severity.HIGH, "Check the host firewall configuration.",
            ),
        ),
    ),
    InspectionScenario(
        scenario_id="network",
        title="Network perimeter inspection",
        description="Simulated review of network perimeter controls.",
        checks=(
            CheckDefinition(
                "NET-001", "Administrative access", "restricted", "restricted",
                Severity.HIGH, "Review the simulated administrative access policy.",
            ),
            CheckDefinition(
                "NET-002", "Unused services", "disabled", "enabled",
                Severity.MEDIUM, "Check whether unused services are disabled.",
            ),
            CheckDefinition(
                "NET-003", "Traffic logging", "enabled", "enabled",
                Severity.MEDIUM, "Check whether traffic events are logged.",
            ),
        ),
    ),
    InspectionScenario(
        scenario_id="secure-room",
        title="Secure room inspection",
        description="Simulated review of physical security controls.",
        checks=(
            CheckDefinition(
                "PHY-001", "Access control", "restricted", "restricted",
                Severity.CRITICAL, "Review the simulated room access policy.",
            ),
            CheckDefinition(
                "PHY-002", "Visitor register", "maintained", "missing",
                Severity.HIGH, "Check the simulated visitor registration process.",
            ),
            CheckDefinition(
                "PHY-003", "Environmental monitoring", "active", "active",
                Severity.MEDIUM, "Check the simulated environmental monitoring state.",
            ),
        ),
    ),
)


def list_scenarios() -> tuple[InspectionScenario, ...]:
    """Return all available educational scenarios."""
    return SCENARIOS


def get_scenario(scenario_id: str) -> InspectionScenario:
    """Return a scenario by its identifier."""
    for scenario in SCENARIOS:
        if scenario.scenario_id == scenario_id:
            return scenario
    raise KeyError(f"Unknown scenario: {scenario_id}")