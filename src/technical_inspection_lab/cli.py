"""Command-line interface for Technical Inspection Lab."""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from technical_inspection_lab.documents import export_docx, export_pdf
from technical_inspection_lab.engine import run_inspection
from technical_inspection_lab.markdown import render_markdown
from technical_inspection_lab.models import InspectionMetadata, InspectionReport
from technical_inspection_lab.scenarios import get_scenario, list_scenarios
from technical_inspection_lab.storage import list_history, save_report


def report_to_dict(report: InspectionReport) -> dict[str, object]:
    """Convert an inspection report into a JSON-compatible dictionary."""
    data = asdict(report)
    data["results"] = [
        {
            **result,
            "status": result["status"].value,
            "severity": result["severity"].value,
        }
        for result in data["results"]
    ]
    data["passed_count"] = report.passed_count
    data["findings_count"] = report.findings_count
    data["simulation"] = True
    return data


def main() -> None:
    """Run the inspection lab CLI."""
    parser = argparse.ArgumentParser(
        prog="inspection-lab",
        description="Educational information security technical inspection simulator.",
    )
    parser.add_argument("--version", action="version", version="inspection-lab 0.1.0")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("list", help="List available inspection scenarios")

    run_parser = commands.add_parser("run", help="Run an educational inspection scenario")
    run_parser.add_argument("scenario_id", help="Scenario identifier")
    run_parser.add_argument("--output", type=Path, help="Save the report to this path")
    run_parser.add_argument(
        "--format",
        choices=("json", "markdown", "docx", "pdf"),
        default="json",
        help="Report format (default: json)",
    )
    run_parser.add_argument(
        "--database",
        type=Path,
        default=Path("reports/inspections.db"),
        help="SQLite history database",
    )
    run_parser.add_argument("--organization", default="", help="Organization name")
    run_parser.add_argument("--object-name", default="", help="Inspection object name")
    run_parser.add_argument("--object-address", default="", help="Inspection object address")
    run_parser.add_argument("--basis", default="", help="Inspection basis or assignment")
    run_parser.add_argument("--executor", default="", help="Inspection executor")
    run_parser.add_argument("--inspection-date", default="", help="Inspection date")
    run_parser.add_argument("--notes", default="", help="Additional notes")

    history_parser = commands.add_parser("history", help="Show recent inspection runs")
    history_parser.add_argument(
        "--database",
        type=Path,
        default=Path("reports/inspections.db"),
        help="SQLite history database",
    )
    history_parser.add_argument("--limit", type=int, default=20)

    args = parser.parse_args()

    if args.command == "list":
        for scenario in list_scenarios():
            print(f"{scenario.scenario_id:14} {scenario.title}")
        return

    if args.command == "history":
        if args.limit < 1:
            parser.error("--limit must be greater than zero")
        records = list_history(args.database, args.limit)
        if not records:
            print("No inspection history found.")
            return
        print("ID  CREATED AT                 SCENARIO       PASSED  FINDINGS")
        for record_id, created, scenario_name, passed, findings in records:
            print(
                f"{record_id:<3} {created:<26} {scenario_name:<14} "
                f"{passed:<7} {findings}"
            )
        return

    if args.command == "run":
        if args.format in ("docx", "pdf") and args.output is None:
            parser.error(f"--output is required when using --format {args.format}")

        try:
            scenario = get_scenario(args.scenario_id)
        except KeyError as error:
            parser.error(str(error))

        metadata = InspectionMetadata(
            organization=args.organization,
            object_name=args.object_name,
            object_address=args.object_address,
            basis=args.basis,
            executor=args.executor,
            inspection_date=args.inspection_date,
            notes=args.notes,
        )
        report = run_inspection(scenario)
        report = InspectionReport(
            scenario_id=report.scenario_id,
            scenario_title=report.scenario_title,
            results=report.results,
            metadata=metadata,
        )

        record_id = save_report(report, args.database)
        print(f"Inspection saved to history: #{record_id}", file=sys.stderr)

        if args.format == "docx":
            args.output.parent.mkdir(parents=True, exist_ok=True)
            export_docx(report, args.output)
        elif args.format == "pdf":
            args.output.parent.mkdir(parents=True, exist_ok=True)
            export_pdf(report, args.output)
        else:
            if args.format == "markdown":
                payload = render_markdown(report)
            else:
                payload = json.dumps(
                    report_to_dict(report),
                    indent=2,
                    ensure_ascii=False,
                )

            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(payload + "\n", encoding="utf-8")
            else:
                print(payload)
                return

        print(f"Report saved: {args.output}")


if __name__ == "__main__":
    main()