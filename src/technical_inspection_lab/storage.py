"""SQLite storage for inspection history."""

import json
import sqlite3
from contextlib import closing
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from technical_inspection_lab.models import InspectionReport


def save_report(report: InspectionReport, database: Path) -> int:
    """Save an inspection report and return its database identifier."""
    database.parent.mkdir(parents=True, exist_ok=True)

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
    payload = json.dumps(data, ensure_ascii=False)

    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute(
            """
                CREATE TABLE IF NOT EXISTS inspections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    scenario_id TEXT NOT NULL,
                    passed_count INTEGER NOT NULL,
                    findings_count INTEGER NOT NULL,
                    report_json TEXT NOT NULL
                )
                """
        )
        cursor = connection.execute(
            """
                INSERT INTO inspections (
                    created_at, scenario_id, passed_count, findings_count, report_json
                ) VALUES (?, ?, ?, ?, ?)
                """,
            (
                datetime.now(UTC).isoformat(),
                report.scenario_id,
                report.passed_count,
                report.findings_count,
                payload,
            ),
        )
        if cursor.lastrowid is None:
            raise RuntimeError("SQLite did not return an inspection identifier")
        return cursor.lastrowid


def list_history(
    database: Path,
    limit: int = 20,
) -> list[tuple[int, str, str, int, int]]:
    """Return recent inspections, newest first."""
    if not database.exists():
        return []

    with closing(sqlite3.connect(database)) as connection:
        rows = connection.execute(
            """
            SELECT id, created_at, scenario_id, passed_count, findings_count
            FROM inspections
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [
        (int(row[0]), str(row[1]), str(row[2]), int(row[3]), int(row[4]))
        for row in rows
    ]
