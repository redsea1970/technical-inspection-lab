"""Markdown report exporter."""

from technical_inspection_lab.models import InspectionReport


def render_markdown(report: InspectionReport) -> str:
    """Render an inspection report as Markdown."""
    lines = [
        f"# {report.scenario_title}",
        "",
        "> Учебная симуляция. Данные не являются результатами реальных измерений.",
        "",
        f"- Идентификатор: `{report.scenario_id}`",
        f"- Успешных проверок: {report.passed_count}",
        f"- Выявлено отклонений: {report.findings_count}",
        "",
        "## Результаты проверок",
        "",
        "| ID | Проверка | Статус | Ожидалось | Получено | Важность |",
        "|---|---|---|---|---|---|",
    ]

    for result in report.results:
        lines.append(
            f"| {result.check_id} | {result.title} | {result.status.value} "
            f"| {result.expected} | {result.observed} | {result.severity.value} |"
        )

    lines.extend(["", "## Описание проверок", ""])
    for result in report.results:
        lines.extend(
            [
                f"### {result.check_id} — {result.title}",
                "",
                result.description,
                "",
            ]
        )

    return "\n".join(lines)
