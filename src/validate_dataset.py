#!/usr/bin/env python3
"""Validate the synthetic data-quality case dataset and report quality issues."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Iterable


ALLOWED_PRIORITIES = {"Low", "Medium", "High", "Urgent"}
ALLOWED_STATUSES = {"Open", "In Investigation", "Awaiting Partner", "Resolved", "Rejected"}
TERMINAL_STATUSES = {"Resolved", "Rejected"}
DATA_PARTNERS = {
    "Atlas Retail": "ATL",
    "Beacon Market": "BCN",
    "Cedar Stores": "CDR",
    "Delta Shop Network": "DLT",
}
REFERENCE_SLA_HOURS = {
    ("Data Intake Operations", "Late Delivery"): 12,
    ("Data Intake Operations", "Schema Mismatch"): 24,
    ("Data Quality Operations", "Missing Store Data"): 24,
    ("Data Quality Operations", "Duplicate Records"): 24,
    ("Data Quality Operations", "Unexpected Sales Movement"): 12,
    ("Reference Data Operations", "Unknown Product Codes"): 36,
    ("Reference Data Operations", "Reference Data Mismatch"): 48,
    ("Partner Support", "Repeated Submission Failure"): 24,
}
ALLOWED_TEAMS = {team for team, _ in REFERENCE_SLA_HOURS}
REQUIRED_FIELDS = {
    "case_id", "analyst_ref", "data_partner", "reporting_week", "source_file_name",
    "owner_team", "issue_type", "priority", "opened_at", "closed_at", "status",
    "resolution_hours", "sla_hours",
}
SOURCE_FILE_PATTERN = re.compile(
    r"^(?P<partner>[A-Z]{3})_(?P<year>\d{4})W(?P<week>\d{2})_sales\.csv$"
)


@dataclass(frozen=True)
class Issue:
    row_number: int
    case_id: str
    rule_code: str
    severity: str
    message: str


def parse_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value.strip())


def validate_rows(rows: Iterable[dict[str, str]]) -> list[Issue]:
    materialized = list(rows)
    issues: list[Issue] = []
    id_counts = Counter(row.get("case_id", "").strip() for row in materialized)

    for row_number, row in enumerate(materialized, start=2):
        case_id = row.get("case_id", "").strip()
        for field in REQUIRED_FIELDS - {"closed_at", "resolution_hours"}:
            if not row.get(field, "").strip():
                issues.append(
                    Issue(row_number, case_id, "DQ_REQUIRED_FIELD", "ERROR", f"Missing {field}.")
                )

        if case_id and id_counts[case_id] > 1:
            issues.append(
                Issue(row_number, case_id, "DQ_DUPLICATE_ID", "ERROR", "Duplicate case_id.")
            )

        priority = row.get("priority", "").strip()
        if priority and priority not in ALLOWED_PRIORITIES:
            issues.append(
                Issue(row_number, case_id, "DQ_PRIORITY", "ERROR", f"Invalid priority: {priority}.")
            )

        status = row.get("status", "").strip()
        if status and status not in ALLOWED_STATUSES:
            issues.append(
                Issue(row_number, case_id, "DQ_STATUS", "ERROR", f"Invalid status: {status}.")
            )

        partner = row.get("data_partner", "").strip()
        partner_code = DATA_PARTNERS.get(partner)
        if partner and partner_code is None:
            issues.append(
                Issue(
                    row_number,
                    case_id,
                    "DQ_DATA_PARTNER",
                    "ERROR",
                    f"Invalid data partner: {partner}.",
                )
            )

        owner_team = row.get("owner_team", "").strip()
        issue_type = row.get("issue_type", "").strip()
        expected_sla = REFERENCE_SLA_HOURS.get((owner_team, issue_type))
        if owner_team and owner_team not in ALLOWED_TEAMS:
            issues.append(
                Issue(
                    row_number,
                    case_id,
                    "DQ_OWNER_TEAM",
                    "ERROR",
                    f"Invalid owner team: {owner_team}.",
                )
            )
        elif owner_team and issue_type and expected_sla is None:
            issues.append(
                Issue(
                    row_number,
                    case_id,
                    "DQ_ISSUE_TYPE",
                    "ERROR",
                    "Issue type is not valid for the selected owner team.",
                )
            )

        try:
            sla_hours = float(row.get("sla_hours", ""))
        except ValueError:
            issues.append(
                Issue(row_number, case_id, "DQ_SLA_HOURS", "ERROR", "sla_hours is not numeric.")
            )
            sla_hours = None
        if expected_sla is not None and sla_hours is not None and sla_hours != expected_sla:
            issues.append(
                Issue(
                    row_number,
                    case_id,
                    "DQ_SLA_REFERENCE",
                    "ERROR",
                    "sla_hours does not match the governed issue-type value.",
                )
            )

        reporting_week: date | None
        try:
            reporting_week = date.fromisoformat(row.get("reporting_week", "").strip())
        except ValueError:
            issues.append(
                Issue(
                    row_number,
                    case_id,
                    "DQ_REPORTING_WEEK",
                    "ERROR",
                    "Invalid reporting_week.",
                )
            )
            reporting_week = None
        if reporting_week is not None and reporting_week.weekday() != 0:
            issues.append(
                Issue(
                    row_number,
                    case_id,
                    "DQ_REPORTING_WEEK_START",
                    "ERROR",
                    "reporting_week must be a Monday.",
                )
            )

        source_file_name = row.get("source_file_name", "").strip()
        source_match = SOURCE_FILE_PATTERN.fullmatch(source_file_name)
        if source_file_name and source_match is None:
            issues.append(
                Issue(
                    row_number,
                    case_id,
                    "DQ_SOURCE_FILE",
                    "ERROR",
                    "source_file_name does not match the synthetic naming convention.",
                )
            )
        elif source_match and partner_code and source_match.group("partner") != partner_code:
            issues.append(
                Issue(
                    row_number,
                    case_id,
                    "DQ_SOURCE_PARTNER",
                    "ERROR",
                    "source_file_name partner code does not match data_partner.",
                )
            )
        if source_match and reporting_week is not None:
            iso_year, iso_week, _ = reporting_week.isocalendar()
            if (
                int(source_match.group("year")) != iso_year
                or int(source_match.group("week")) != iso_week
            ):
                issues.append(
                    Issue(
                        row_number,
                        case_id,
                        "DQ_SOURCE_WEEK",
                        "ERROR",
                        "source_file_name week does not match reporting_week.",
                    )
                )

        try:
            opened_at = parse_datetime(row.get("opened_at", ""))
        except ValueError:
            issues.append(
                Issue(row_number, case_id, "DQ_OPENED_AT", "ERROR", "Invalid opened_at.")
            )
            continue

        closed_value = row.get("closed_at", "").strip()
        resolution_value = row.get("resolution_hours", "").strip()
        if status in TERMINAL_STATUSES and not closed_value:
            issues.append(
                Issue(
                    row_number,
                    case_id,
                    "DQ_TERMINAL_DATE",
                    "ERROR",
                    "Terminal case is missing closed_at.",
                )
            )
            continue
        if status not in TERMINAL_STATUSES and closed_value:
            issues.append(
                Issue(
                    row_number,
                    case_id,
                    "DQ_NONTERMINAL_DATE",
                    "ERROR",
                    "Non-terminal case contains closed_at.",
                )
            )

        if closed_value:
            try:
                closed_at = parse_datetime(closed_value)
            except ValueError:
                issues.append(
                    Issue(row_number, case_id, "DQ_CLOSED_AT", "ERROR", "Invalid closed_at.")
                )
                continue
            if closed_at < opened_at:
                issues.append(
                    Issue(
                        row_number,
                        case_id,
                        "DQ_DATE_ORDER",
                        "ERROR",
                        "closed_at occurs before opened_at.",
                    )
                )
                continue

            expected_hours = (closed_at - opened_at).total_seconds() / 3600
            try:
                resolution_hours = float(resolution_value)
            except ValueError:
                issues.append(
                    Issue(
                        row_number,
                        case_id,
                        "DQ_NUMERIC_HOURS",
                        "ERROR",
                        "resolution_hours is not numeric.",
                    )
                )
                continue
            if abs(resolution_hours - expected_hours) > 0.11:
                issues.append(
                    Issue(
                        row_number,
                        case_id,
                        "DQ_RESOLUTION_HOURS",
                        "ERROR",
                        "resolution_hours does not match the case timestamps.",
                    )
                )
            if sla_hours is not None and resolution_hours > sla_hours:
                issues.append(
                    Issue(
                        row_number,
                        case_id,
                        "OPS_SLA_BREACH",
                        "WARNING",
                        "Case exceeded its SLA threshold.",
                    )
                )
        elif resolution_value:
            issues.append(
                Issue(
                    row_number,
                    case_id,
                    "DQ_OPEN_RESOLUTION_TIME",
                    "ERROR",
                    "Open case contains resolution_hours.",
                )
            )

    return issues


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader), reader.fieldnames or []


def build_summary(rows: list[dict[str, str]], issues: list[Issue]) -> dict[str, object]:
    error_rows = {issue.row_number for issue in issues if issue.severity == "ERROR"}
    return {
        "dataset": "synthetic retail data-quality case portfolio data",
        "total_rows": len(rows),
        "valid_rows": len(rows) - len(error_rows),
        "error_count": sum(issue.severity == "ERROR" for issue in issues),
        "warning_count": sum(issue.severity == "WARNING" for issue in issues),
        "rule_counts": dict(sorted(Counter(issue.rule_code for issue in issues).items())),
        "issues": [asdict(issue) for issue in issues],
    }


def validate_file(path: Path) -> tuple[dict[str, object], list[Issue]]:
    rows, fieldnames = read_csv(path)
    missing_columns = sorted(REQUIRED_FIELDS - set(fieldnames))
    issues = (
        [
            Issue(
                1,
                "",
                "DQ_REQUIRED_COLUMNS",
                "ERROR",
                f"Missing columns: {', '.join(missing_columns)}.",
            )
        ]
        if missing_columns
        else validate_rows(rows)
    )
    return build_summary(rows, issues), issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--json-output", type=Path)
    args = parser.parse_args()
    summary, issues = validate_file(args.dataset)
    print(json.dumps({key: value for key, value in summary.items() if key != "issues"}, indent=2))
    if args.json_output:
        args.json_output.parent.mkdir(parents=True, exist_ok=True)
        args.json_output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return 1 if any(issue.severity == "ERROR" for issue in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
