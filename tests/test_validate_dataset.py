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

    def test_duplicate_request_id_is_detected(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[1]["request_id"] = rows[0]["request_id"]
        self.assertIn("DQ_DUPLICATE_ID", self.rule_codes(rows))

    def test_terminal_request_requires_decision_date(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[0]["status"] = "Completed"
        rows[0]["decision_date"] = ""
        rows[0]["processing_hours"] = ""
        self.assertIn("DQ_TERMINAL_DATE", self.rule_codes(rows))

    def test_decision_cannot_precede_submission(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[0]["status"] = "Completed"
        rows[0]["submission_date"] = "2026-03-10 10:00"
        rows[0]["decision_date"] = "2026-03-09 10:00"
        rows[0]["processing_hours"] = "-24.0"
        self.assertIn("DQ_DATE_ORDER", self.rule_codes(rows))

    def test_request_type_must_match_department(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[0]["department"] = "IT Support"
        rows[0]["request_type"] = "Expense Query"
        self.assertIn("DQ_REQUEST_TYPE", self.rule_codes(rows))

    def test_sla_must_match_governed_reference(self) -> None:
        rows = copy.deepcopy(self.rows)
        rows[0]["sla_hours"] = "999"
        self.assertIn("DQ_SLA_REFERENCE", self.rule_codes(rows))


if __name__ == "__main__":
    unittest.main()
