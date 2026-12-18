# Requirements traceability

This matrix links the main requirements of the fictional retail data-quality case-management scenario to repository evidence.

| Requirement | Repository evidence | Status |
|---|---|---|
| Register a data-quality case | FRS and use-case documentation | Designed |
| Capture partner, reporting week, and source file | SQL schema, data dictionary, sample dataset | Implemented |
| Centralized relational storage | `Database/digital_process_support_schema.sql` | Implemented as SQL schema |
| Governed owner-team and issue-type classification | SQL schema, validator, data dictionary | Implemented |
| Case lifecycle management | Status reference data and `case_status_history` | Implemented as SQL design |
| Status and audit visibility | Functional specification and relational model | Designed |
| Reporting-ready structured export | `data/sample_cases.csv` | Implemented |
| Resolution-time measurement | Dataset fields and analytical SQL | Implemented |
| SLA and backlog monitoring | Dataset, validator warnings, and analytical SQL | Implemented |
| Data-partner and filename consistency controls | `src/validate_dataset.py` and automated tests | Implemented |
| Power BI dashboard | Dataset and KPI specification only | Planned |
| Production file transfer and ingestion | None | Out of scope |
| Authentication and notifications | Documentation only | Out of scope |
| Production deployment | None | Out of scope |

## Status definitions

- **Implemented** means executable code, SQL, or data exists in the repository.
- **Designed** means the expected behaviour is documented but no production application is included.
- **Planned** means the extension is described but no completed artifact is claimed.
- **Out of scope** means the feature is intentionally excluded from this portfolio release.
