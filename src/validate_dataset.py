#!/usr/bin/env python3
"""Validate the synthetic operational request dataset and report quality issues."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable


ALLOWED_PRIORITIES = {"Low", "Medium", "High", "Urgent"}
ALLOWED_STATUSES = {"Submitted", "In Progress", "Completed", "Rejected"}
TERMINAL_STATUSES = {"Completed", "Rejected"}
REFERENCE_SLA_HOURS = {
    ("People Operations", "Employment Letter"): 72,
    ("People Operations", "Policy Clarification"): 72,
    ("IT Support", "System Access"): 24,
    ("Finance Operations", "Expense Query"): 48,
    ("Facilities", "Workplace Support"): 120,
}
ALLOWED_DEPARTMENTS = {department for department, _ in REFERENCE_SLA_HOURS}
REQUIRED_FIELDS = {
    "request_id", "requester_ref", "department", "request_type", "priority",
    "submission_date", "decision_date", "status", "processing_hours", "sla_hours",
}


@dataclass(frozen=True)
class Issue:
    row_number: int
    request_id: str
    rule_code: str
    severity: str
    message: str


def parse_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value.strip())


def validate_rows(rows: Iterable[dict[str, str]]) -> list[Issue]:
    materialized = list(rows)
    issues: list[Issue] = []
    id_counts = Counter(row.get("request_id", "").strip() for row in materialized)

    for row_number, row in enumerate(materialized, start=2):
        request_id = row.get("request_id", "").strip()
        for field in REQUIRED_FIELDS - {"decision_date", "processing_hours"}:
            if not row.get(field, "").strip():
                issues.append(Issue(row_number, request_id, "DQ_REQUIRED_FIELD", "ERROR", f"Missing {field}."))

        if request_id and id_counts[request_id] > 1:
            issues.append(Issue(row_number, request_id, "DQ_DUPLICATE_ID", "ERROR", "Duplicate request_id."))

        priority = row.get("priority", "").strip()
        if priority and priority not in ALLOWED_PRIORITIES:
            issues.append(Issue(row_number, request_id, "DQ_PRIORITY", "ERROR", f"Invalid priority: {priority}."))

        status = row.get("status", "").strip()
        if status and status not in ALLOWED_STATUSES:
            issues.append(Issue(row_number, request_id, "DQ_STATUS", "ERROR", f"Invalid status: {status}."))

        department = row.get("department", "").strip()
        request_type = row.get("request_type", "").strip()
        expected_sla = REFERENCE_SLA_HOURS.get((department, request_type))
        if department and department not in ALLOWED_DEPARTMENTS:
            issues.append(Issue(row_number, request_id, "DQ_DEPARTMENT", "ERROR", f"Invalid department: {department}."))
        elif department and request_type and expected_sla is None:
            issues.append(Issue(row_number, request_id, "DQ_REQUEST_TYPE", "ERROR", "Request type is not valid for the selected department."))

        try:
            sla_hours = float(row.get("sla_hours", ""))
        except ValueError:
            issues.append(Issue(row_number, request_id, "DQ_SLA_HOURS", "ERROR", "sla_hours is not numeric."))
            sla_hours = None
        if expected_sla is not None and sla_hours is not None and sla_hours != expected_sla:
            issues.append(Issue(row_number, request_id, "DQ_SLA_REFERENCE", "ERROR", "sla_hours does not match the governed request-type value."))

        try:
            submitted_at = parse_datetime(row.get("submission_date", ""))
        except ValueError:
            issues.append(Issue(row_number, request_id, "DQ_SUBMISSION_DATE", "ERROR", "Invalid submission_date."))
            continue

        decision_value = row.get("decision_date", "").strip()
        processing_value = row.get("processing_hours", "").strip()
        if status in TERMINAL_STATUSES and not decision_value:
            issues.append(Issue(row_number, request_id, "DQ_TERMINAL_DATE", "ERROR", "Terminal request is missing decision_date."))
            continue
        if status not in TERMINAL_STATUSES and decision_value:
            issues.append(Issue(row_number, request_id, "DQ_NONTERMINAL_DATE", "ERROR", "Non-terminal request contains decision_date."))

        if decision_value:
            try:
                decision_at = parse_datetime(decision_value)
            except ValueError:
                issues.append(Issue(row_number, request_id, "DQ_DECISION_DATE", "ERROR", "Invalid decision_date."))
                continue
            if decision_at < submitted_at:
                issues.append(Issue(row_number, request_id, "DQ_DATE_ORDER", "ERROR", "decision_date occurs before submission_date."))
                continue

            expected_hours = (decision_at - submitted_at).total_seconds() / 3600
            try:
                processing_hours = float(processing_value)
            except ValueError:
                issues.append(Issue(row_number, request_id, "DQ_NUMERIC_HOURS", "ERROR", "processing_hours is not numeric."))
                continue
            if abs(processing_hours - expected_hours) > 0.11:
                issues.append(Issue(row_number, request_id, "DQ_PROCESSING_HOURS", "ERROR", "processing_hours does not match the request timestamps."))
            if sla_hours is not None and processing_hours > sla_hours:
                issues.append(Issue(row_number, request_id, "OPS_SLA_BREACH", "WARNING", "Request exceeded its SLA threshold."))
        elif processing_value:
            issues.append(Issue(row_number, request_id, "DQ_OPEN_PROCESSING_TIME", "ERROR", "Open request contains processing_hours."))

    return issues


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader), reader.fieldnames or []


def build_summary(rows: list[dict[str, str]], issues: list[Issue]) -> dict[str, object]:
    error_rows = {issue.row_number for issue in issues if issue.severity == "ERROR"}
    return {
        "dataset": "synthetic portfolio data",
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
        [Issue(1, "", "DQ_REQUIRED_COLUMNS", "ERROR", f"Missing columns: {', '.join(missing_columns)}.")]
        if missing_columns else validate_rows(rows)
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
