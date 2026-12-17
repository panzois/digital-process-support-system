#!/usr/bin/env python3
"""Generate a deterministic synthetic request dataset for the portfolio project."""

from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


DEPARTMENTS = {
    "People Operations": ["Employment Letter", "Policy Clarification"],
    "IT Support": ["System Access"],
    "Finance Operations": ["Expense Query"],
    "Facilities": ["Workplace Support"],
}
PRIORITIES = ["Low", "Medium", "High", "Urgent"]
PRIORITY_WEIGHTS = [0.20, 0.48, 0.24, 0.08]
STATUSES = ["Completed", "Rejected", "Submitted", "In Progress"]
STATUS_WEIGHTS = [0.65, 0.20, 0.08, 0.07]
SLA_HOURS = {
    "Employment Letter": 72,
    "System Access": 24,
    "Expense Query": 48,
    "Workplace Support": 120,
    "Policy Clarification": 72,
}
FIELDS = [
    "request_id", "requester_ref", "department", "request_type", "priority",
    "submission_date", "decision_date", "status", "processing_hours", "sla_hours",
]


def build_rows(count: int = 120, seed: int = 20260307) -> list[dict[str, str]]:
    rng = random.Random(seed)
    start = datetime(2026, 1, 5, 8, 0)
    rows: list[dict[str, str]] = []

    for index in range(1, count + 1):
        department = rng.choice(list(DEPARTMENTS))
        request_type = rng.choice(DEPARTMENTS[department])
        priority = rng.choices(PRIORITIES, weights=PRIORITY_WEIGHTS, k=1)[0]
        status = rng.choices(STATUSES, weights=STATUS_WEIGHTS, k=1)[0]
        submitted_at = start + timedelta(
            days=rng.randint(0, 174), hours=rng.randint(0, 9), minutes=rng.choice([0, 15, 30, 45])
        )

        decision_at: datetime | None = None
        processing_hours = ""
        if status in {"Completed", "Rejected"}:
            base_hours = {"Low": 72, "Medium": 48, "High": 30, "Urgent": 12}[priority]
            elapsed = max(2, round(rng.gauss(base_hours, max(4, base_hours * 0.45)), 1))
            decision_at = submitted_at + timedelta(hours=elapsed)
            processing_hours = f"{elapsed:.1f}"

        rows.append({
            "request_id": f"REQ-{index:04d}",
            "requester_ref": f"USR-{1000 + rng.randint(1, 350):04d}",
            "department": department,
            "request_type": request_type,
            "priority": priority,
            "submission_date": submitted_at.isoformat(sep=" ", timespec="minutes"),
            "decision_date": decision_at.isoformat(sep=" ", timespec="minutes") if decision_at else "",
            "status": status,
            "processing_hours": processing_hours,
            "sla_hours": str(SLA_HOURS[request_type]),
        })

    return sorted(rows, key=lambda row: (row["submission_date"], row["request_id"]))


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", default="data/sample_requests.csv")
    parser.add_argument("--rows", type=int, default=120)
    parser.add_argument("--seed", type=int, default=20260307)
    args = parser.parse_args()
    write_csv(Path(args.output), build_rows(args.rows, args.seed))


if __name__ == "__main__":
    main()
