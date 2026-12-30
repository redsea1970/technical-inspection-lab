"""Domain models for simulated technical inspections."""

from dataclasses import dataclass, field
from enum import StrEnum


class Severity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class CheckStatus(StrEnum):
    PASS = "pass"
    FINDING = "finding"


@dataclass(frozen=True)
class CheckDefinition:
    check_id: str
    title: str
    expected: str
    observed: str
    severity: Severity
    description: str


@dataclass(frozen=True)
class InspectionScenario:
    scenario_id: str
    title: str
    description: str
    checks: tuple[CheckDefinition, ...]


@dataclass(frozen=True)
class CheckResult:
    check_id: str
    title: str
    status: CheckStatus
    expected: str
    observed: str
    severity: Severity
    description: str


@dataclass(frozen=True)
class InspectionMetadata:
    organization: str = ""
    object_name: str = ""
    object_address: str = ""
    basis: str = ""
    executor: str = ""
    inspection_date: str = ""
    notes: str = ""


@dataclass(frozen=True)
class InspectionReport:
    scenario_id: str
    scenario_title: str
    results: tuple[CheckResult, ...]
    metadata: InspectionMetadata = field(default_factory=InspectionMetadata)

    @property
    def passed_count(self) -> int:
        return sum(result.status is CheckStatus.PASS for result in self.results)

    @property
    def findings_count(self) -> int:
        return sum(result.status is CheckStatus.FINDING for result in self.results)