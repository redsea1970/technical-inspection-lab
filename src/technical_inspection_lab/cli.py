"""Command-line interface for Technical Inspection Lab."""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from technical_inspection_lab.engine import run_inspection
from technical_inspection_lab.markdown import render_markdown
from technical_inspection_lab.models import InspectionReport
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
        choices=("json", "markdown"),
        default="json",
        help="Report format (default: json)",
    )
    run_parser.add_argument(
        "--database",
        type=Path,
        default=Path("reports/inspections.db"),
        help="SQLite history database",
    )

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
        try:
            scenario = get_scenario(args.scenario_id)
        except KeyError as error:
            parser.error(str(error))

        report = run_inspection(scenario)
        record_id = save_report(report, args.database)
        print(f"Inspection saved to history: #{record_id}", file=sys.stderr)

        if args.format == "markdown":
            payload = render_markdown(report)
        else:
            payload = json.dumps(report_to_dict(report), indent=2, ensure_ascii=False)

        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(payload + "\n", encoding="utf-8")
            print(f"Report saved: {args.output}")
        else:
            print(payload)


if __name__ == "__main__":
    main()

