from __future__ import annotations

import copy
import unittest

from src.generate_sample_data import build_rows
from src.validate_dataset import validate_rows


class DatasetValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rows = build_rows(count=12, seed=7)

    def rule_codes(self, rows: list[dict[str, str]]) -> set[str]:
        return {issue.rule_code for issue in validate_rows(rows)}

    def test_generated_dataset_has_no_validation_errors(self) -> None:
        errors = [issue for issue in validate_rows(self.rows) if issue.severity == "ERROR"]
        self.assertEqual([], errors)

    def test_duplicate_case_id_is_detected(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[1]["case_id"] = rows[0]["case_id"]
        self.assertIn("DQ_DUPLICATE_ID", self.rule_codes(rows))

    def test_terminal_case_requires_closed_at(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[0]["status"] = "Resolved"
        rows[0]["closed_at"] = ""
        rows[0]["resolution_hours"] = ""
        self.assertIn("DQ_TERMINAL_DATE", self.rule_codes(rows))

    def test_closed_at_cannot_precede_opened_at(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[0]["status"] = "Resolved"
        rows[0]["opened_at"] = "2026-03-10 10:00"
        rows[0]["closed_at"] = "2026-03-09 10:00"
        rows[0]["resolution_hours"] = "-24.0"
        self.assertIn("DQ_DATE_ORDER", self.rule_codes(rows))

    def test_issue_type_must_match_owner_team(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[0]["owner_team"] = "Data Intake Operations"
        rows[0]["issue_type"] = "Unknown Product Codes"
        self.assertIn("DQ_ISSUE_TYPE", self.rule_codes(rows))

    def test_sla_must_match_governed_reference(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[0]["sla_hours"] = "999"
        self.assertIn("DQ_SLA_REFERENCE", self.rule_codes(rows))

    def test_unknown_data_partner_is_detected(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[0]["data_partner"] = "Unknown Partner"
        self.assertIn("DQ_DATA_PARTNER", self.rule_codes(rows))

    def test_source_file_week_must_match_reporting_week(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[0]["source_file_name"] = rows[0]["source_file_name"].replace(
            "_sales.csv", "_sales_v2.csv"
        )
        self.assertIn("DQ_SOURCE_FILE", self.rule_codes(rows))

    def test_reporting_week_must_start_on_monday(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[0]["reporting_week"] = "2026-03-10"
        self.assertIn("DQ_REPORTING_WEEK_START", self.rule_codes(rows))


if __name__ == "__main__":
    unittest.main()
