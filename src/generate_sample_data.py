#!/usr/bin/env python3
"""Generate a deterministic synthetic data-quality case dataset."""

from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


TEAM_CASE_TYPES = {
    "Data Intake Operations": ["Late Delivery", "Schema Mismatch"],
    "Data Quality Operations": [
        "Missing Store Data", "Duplicate Records", "Unexpected Sales Movement",
    ],
    "Reference Data Operations": ["Unknown Product Codes", "Reference Data Mismatch"],
    "Partner Support": ["Repeated Submission Failure"],
}
DATA_PARTNERS = {
    "Atlas Retail": "ATL",
    "Beacon Market": "BCN",
    "Cedar Stores": "CDR",
    "Delta Shop Network": "DLT",
}
PRIORITIES = ["Low", "Medium", "High", "Urgent"]
PRIORITY_WEIGHTS = [0.18, 0.46, 0.28, 0.08]
STATUSES = ["Resolved", "Rejected", "Open", "In Investigation", "Awaiting Partner"]
STATUS_WEIGHTS = [0.58, 0.10, 0.09, 0.14, 0.09]
TERMINAL_STATUSES = {"Resolved", "Rejected"}
SLA_HOURS = {
    "Late Delivery": 12,
    "Schema Mismatch": 24,
    "Missing Store Data": 24,
    "Duplicate Records": 24,
    "Unexpected Sales Movement": 12,
    "Unknown Product Codes": 36,
    "Reference Data Mismatch": 48,
    "Repeated Submission Failure": 24,
}
FIELDS = [
    "case_id", "analyst_ref", "data_partner", "reporting_week", "source_file_name",
    "owner_team", "issue_type", "priority", "opened_at", "closed_at", "status",
    "resolution_hours", "sla_hours",
]


def build_rows(count: int = 120, seed: int = 20260307) -> list[dict[str, str]]:
    rng = random.Random(seed)
    start = datetime(2026, 1, 5, 8, 0)
    rows: list[dict[str, str]] = []

    for index in range(1, count + 1):
        owner_team = rng.choice(list(TEAM_CASE_TYPES))
        issue_type = rng.choice(TEAM_CASE_TYPES[owner_team])
        data_partner = rng.choice(list(DATA_PARTNERS))
        partner_code = DATA_PARTNERS[data_partner]
        priority = rng.choices(PRIORITIES, weights=PRIORITY_WEIGHTS, k=1)[0]
        status = rng.choices(STATUSES, weights=STATUS_WEIGHTS, k=1)[0]
        opened_at = start + timedelta(
            days=rng.randint(0, 174),
            hours=rng.randint(0, 9),
            minutes=rng.choice([0, 15, 30, 45]),
        )
        reporting_week = (opened_at - timedelta(days=opened_at.weekday())).date()
        iso_year, iso_week, _ = reporting_week.isocalendar()
        source_file_name = f"{partner_code}_{iso_year}W{iso_week:02d}_sales.csv"

        closed_at: datetime | None = None
        resolution_hours = ""
        if status in TERMINAL_STATUSES:
            base_hours = {"Low": 42, "Medium": 28, "High": 18, "Urgent": 8}[priority]
            elapsed = max(2, round(rng.gauss(base_hours, max(3, base_hours * 0.45)), 1))
            closed_at = opened_at + timedelta(hours=elapsed)
            resolution_hours = f"{elapsed:.1f}"

        rows.append({
            "case_id": f"DQC-{index:04d}",
            "analyst_ref": f"ANL-{1000 + rng.randint(1, 180):04d}",
            "data_partner": data_partner,
            "reporting_week": reporting_week.isoformat(),
            "source_file_name": source_file_name,
            "owner_team": owner_team,
            "issue_type": issue_type,
            "priority": priority,
            "opened_at": opened_at.isoformat(sep=" ", timespec="minutes"),
            "closed_at": closed_at.isoformat(sep=" ", timespec="minutes") if closed_at else "",
            "status": status,
            "resolution_hours": resolution_hours,
            "sla_hours": str(SLA_HOURS[issue_type]),
        })

    return sorted(rows, key=lambda row: (row["opened_at"], row["case_id"]))


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", default="data/sample_cases.csv")
    parser.add_argument("--rows", type=int, default=120)
    parser.add_argument("--seed", type=int, default=20260307)
    args = parser.parse_args()
    write_csv(Path(args.output), build_rows(args.rows, args.seed))


if __name__ == "__main__":
    main()
