"""DOCX and PDF document exporters for simulated inspection reports."""

from pathlib import Path
from xml.sax.saxutils import escape

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from technical_inspection_lab.models import InspectionReport

DISCLAIMER = (
    "Учебная симуляция. Данные не являются результатами реальных измерений "
    "или официальным заключением."
)

METADATA_LABELS = (
    ("Организация", "organization"),
    ("Объект обследования", "object_name"),
    ("Адрес объекта", "object_address"),
    ("Основание", "basis"),
    ("Исполнитель", "executor"),
    ("Дата обследования", "inspection_date"),
    ("Примечания", "notes"),
)


def _metadata_rows(report: InspectionReport) -> list[tuple[str, str]]:
    """Return populated inspection metadata fields."""
    return [
        (label, str(getattr(report.metadata, attribute)))
        for label, attribute in METADATA_LABELS
        if getattr(report.metadata, attribute)
    ]


def export_docx(report: InspectionReport, output: Path) -> None:
    """Export an inspection report to a DOCX document."""
    output.parent.mkdir(parents=True, exist_ok=True)

    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)

    title = document.add_heading(report.scenario_title, level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    disclaimer = document.add_paragraph()
    disclaimer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    disclaimer_run = disclaimer.add_run(DISCLAIMER)
    disclaimer_run.bold = True
    disclaimer_run.font.size = Pt(9)

    document.add_heading("Паспорт обследования", level=1)
    metadata_table = document.add_table(rows=0, cols=2)
    metadata_table.style = "Table Grid"

    metadata_rows = _metadata_rows(report)
    if metadata_rows:
        for label, value in metadata_rows:
            cells = metadata_table.add_row().cells
            cells[0].text = label
            cells[1].text = value
    else:
        cells = metadata_table.add_row().cells
        cells[0].text = "Данные"
        cells[1].text = "Не указаны"

    document.add_heading("Сводка", level=1)
    document.add_paragraph(f"Идентификатор сценария: {report.scenario_id}")
    document.add_paragraph(f"Успешных проверок: {report.passed_count}")
    document.add_paragraph(f"Выявлено отклонений: {report.findings_count}")

    document.add_heading("Результаты проверок", level=1)
    results_table = document.add_table(rows=1, cols=6)
    results_table.style = "Table Grid"

    headers = (
        "ID",
        "Проверка",
        "Статус",
        "Ожидалось",
        "Получено",
        "Важность",
    )
    for cell, value in zip(results_table.rows[0].cells, headers, strict=True):
        cell.text = value

    for result in report.results:
        cells = results_table.add_row().cells
        values = (
            result.check_id,
            result.title,
            result.status.value,
            result.expected,
            result.observed,
            result.severity.value,
        )
        for cell, value in zip(cells, values, strict=True):
            cell.text = value

    document.add_heading("Описание проверок", level=1)
    for result in report.results:
        document.add_heading(f"{result.check_id} — {result.title}", level=2)
        document.add_paragraph(result.description)

    document.save(str(output))


def _register_pdf_font() -> str:
    """Register a Unicode font capable of rendering Cyrillic text."""
    candidates = (
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/calibri.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/dejavu/DejaVuSans.ttf"),
    )

    for font_path in candidates:
        if font_path.is_file():
            pdfmetrics.registerFont(TTFont("InspectionUnicode", str(font_path)))
            return "InspectionUnicode"

    raise FileNotFoundError(
        "A Cyrillic-capable TrueType font was not found. "
        "Install DejaVu Sans or Arial to export PDF documents."
    )


def export_pdf(report: InspectionReport, output: Path) -> None:
    """Export an inspection report to a PDF document."""
    output.parent.mkdir(parents=True, exist_ok=True)
    font_name = _register_pdf_font()

    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="InspectionTitle",
            parent=styles["Title"],
            fontName=font_name,
            fontSize=16,
            leading=20,
            alignment=TA_CENTER,
            spaceAfter=8 * mm,
        )
    )
    styles.add(
        ParagraphStyle(
            name="InspectionBody",
            parent=styles["BodyText"],
            fontName=font_name,
            fontSize=8,
            leading=11,
        )
    )
    styles.add(
        ParagraphStyle(
            name="InspectionHeading",
            parent=styles["Heading2"],
            fontName=font_name,
            fontSize=11,
            leading=14,
            spaceBefore=5 * mm,
            spaceAfter=2 * mm,
        )
    )
    styles.add(
        ParagraphStyle(
            name="InspectionDisclaimer",
            parent=styles["BodyText"],
            fontName=font_name,
            fontSize=8,
            leading=11,
            textColor=colors.darkred,
            alignment=TA_CENTER,
        )
    )

    body = styles["InspectionBody"]
    story: list[Flowable] = [
        Paragraph(escape(report.scenario_title), styles["InspectionTitle"]),
        Paragraph(escape(DISCLAIMER), styles["InspectionDisclaimer"]),
        Spacer(1, 5 * mm),
        Paragraph("Паспорт обследования", styles["InspectionHeading"]),
    ]

    metadata_rows = _metadata_rows(report)
    metadata_data = [
        [
            Paragraph(escape(label), body),
            Paragraph(escape(value), body),
        ]
        for label, value in metadata_rows
    ]
    if not metadata_data:
        metadata_data = [[Paragraph("Данные", body), Paragraph("Не указаны", body)]]

    metadata_table = Table(metadata_data, colWidths=[45 * mm, 145 * mm])
    metadata_table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("BACKGROUND", (0, 0), (0, -1), colors.whitesmoke),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.extend(
        [
            metadata_table,
            Paragraph("Сводка", styles["InspectionHeading"]),
            Paragraph(f"Идентификатор сценария: {escape(report.scenario_id)}", body),
            Paragraph(f"Успешных проверок: {report.passed_count}", body),
            Paragraph(f"Выявлено отклонений: {report.findings_count}", body),
            Paragraph("Результаты проверок", styles["InspectionHeading"]),
        ]
    )

    headers = ("ID", "Проверка", "Статус", "Ожидалось", "Получено", "Важность")
    result_data = [[Paragraph(escape(value), body) for value in headers]]

    for result in report.results:
        values = (
            result.check_id,
            result.title,
            result.status.value,
            result.expected,
            result.observed,
            result.severity.value,
        )
        result_data.append([Paragraph(escape(value), body) for value in values])

    results_table = Table(
        result_data,
        colWidths=[15 * mm, 43 * mm, 20 * mm, 39 * mm, 39 * mm, 25 * mm],
        repeatRows=1,
    )
    results_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.extend(
        [
            results_table,
            Paragraph("Описание проверок", styles["InspectionHeading"]),
        ]
    )

    for result in report.results:
        story.append(
            Paragraph(
                f"<b>{escape(result.check_id)} — {escape(result.title)}</b>",
                body,
            )
        )
        story.append(Paragraph(escape(result.description), body))
        story.append(Spacer(1, 2 * mm))

    document = SimpleDocTemplate(
        str(output),
        pagesize=landscape(A4),
        rightMargin=10 * mm,
        leftMargin=10 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm,
        title=report.scenario_title,
        author="Technical Inspection Lab",
    )
    document.build(story)