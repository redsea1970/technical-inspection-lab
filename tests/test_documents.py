from pathlib import Path

from docx import Document

from technical_inspection_lab.documents import export_docx, export_pdf
from technical_inspection_lab.engine import run_inspection
from technical_inspection_lab.scenarios import get_scenario


def test_export_docx_creates_valid_document(tmp_path: Path) -> None:
    report = run_inspection(get_scenario("workstation"))
    output = tmp_path / "inspection.docx"

    export_docx(report, output)

    assert output.is_file()
    assert output.stat().st_size > 0

    document = Document(str(output))
    text = "\n".join(paragraph.text for paragraph in document.paragraphs)

    assert "Workstation security inspection" in text
    assert "Учебная симуляция" in text
    assert "Паспорт обследования" in text


def test_export_pdf_creates_valid_document(tmp_path: Path) -> None:
    report = run_inspection(get_scenario("network"))
    output = tmp_path / "inspection.pdf"

    export_pdf(report, output)

    assert output.is_file()
    assert output.stat().st_size > 0
    assert output.read_bytes().startswith(b"%PDF-")