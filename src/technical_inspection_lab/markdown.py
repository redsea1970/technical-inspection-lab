"""Markdown report exporter."""

from technical_inspection_lab.models import InspectionReport


def render_markdown(report: InspectionReport) -> str:
    """Render an inspection report as Markdown."""
    metadata = report.metadata
    lines = [
        f"# {report.scenario_title}",
        "",
        "> Учебная симуляция. Данные не являются результатами реальных измерений.",
        "",
        f"- Идентификатор сценария: `{report.scenario_id}`",
    ]

    metadata_fields = (
        ("Организация", metadata.organization),
        ("Объект обследования", metadata.object_name),
        ("Адрес объекта", metadata.object_address),
        ("Основание", metadata.basis),
        ("Исполнитель", metadata.executor),
        ("Дата обследования", metadata.inspection_date),
        ("Примечания", metadata.notes),
    )

    populated_fields = [
        (label, value) for label, value in metadata_fields if value
    ]

    if populated_fields:
        lines.extend(["", "## Паспорт обследования", ""])
        for label, value in populated_fields:
            lines.append(f"- **{label}:** {value}")

    lines.extend(
        [
            "",
            "## Сводка",
            "",
            f"- Успешных проверок: {report.passed_count}",
            f"- Выявлено отклонений: {report.findings_count}",
            "",
            "## Результаты проверок",
            "",
            "| ID | Проверка | Статус | Ожидалось | Получено | Важность |",
            "|---|---|---|---|---|---|",
        ]
    )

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