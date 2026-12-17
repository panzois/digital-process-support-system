# Requirements traceability

This document links the main business and functional requirements to the repository evidence available in the current portfolio release.

| Requirement | Repository evidence | Status |
|---|---|---|
| Digital request submission design | FRS and use-case documentation | Designed |
| Centralized relational storage | `Database/digital_process_support_schema.sql` | Implemented as SQL schema |
| Department and priority classification | SQL schema, data dictionary, sample dataset | Implemented |
| Request lifecycle management | Status reference data and `request_status_history` | Implemented as SQL design |
| Status visibility | Functional specification and analytical dataset | Designed |
| Reporting-ready structured export | `data/sample_requests.csv` | Implemented |
| Resolution-time measurement | Dataset fields and analytical SQL | Implemented |
| SLA monitoring | Dataset, validator warnings, and analytical SQL | Implemented |
| Data-quality controls | `src/validate_dataset.py` and automated tests | Implemented |
| Power BI dashboard | Dataset and KPI specification only | Planned |
| Authentication and notifications | Documentation only | Out of scope |
| Production deployment | None | Out of scope |

## Status definitions

- **Implemented** means executable code, SQL, or data exists in the repository.
- **Designed** means the expected behaviour is documented but no production application is included.
- **Planned** means the extension is described but no completed artifact is claimed.
- **Out of scope** means the feature is intentionally excluded from this portfolio release.
