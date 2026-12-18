# Digital Process Support System

**Data Quality Case Management for a Fictional Retail Market Intelligence Provider**

A portfolio case study showing how a fragmented email-and-spreadsheet process for retail data-quality incidents can be redesigned as a governed, measurable workflow. The solution connects business requirements, process modelling, relational data design, synthetic data, Python validation, SQL monitoring, and automated tests.

> **Confidentiality statement:** This is an independently created synthetic portfolio case study. It does not reproduce or disclose any employer or client data, system, code, workflow, terminology, thresholds, or confidential information.

## Project status

| Area | Status |
|---|---|
| Business and functional requirements | Complete |
| Process, use-case, and data modelling | Complete |
| Relational database design and data dictionary | Complete |
| 120-row synthetic case dataset | Complete |
| Automated data-quality validation | Complete |
| SQL KPI queries | Complete |
| Continuous integration | Complete |
| Power BI dashboard | Planned extension |
| Production application and deployment | Out of scope |

The repository contains an implemented data and validation layer plus a fully documented target workflow. It does **not** claim to be a deployed enterprise platform.

## Business context

A fictional retail market intelligence provider receives scheduled sales files from retail data partners. When a delivery contains missing stores, duplicate records, unknown product codes, schema changes, or unusual sales movements, the incident must be investigated before the data can be treated as reporting-ready.

In the current-state process, issues are tracked through email threads and manually maintained spreadsheets. This creates:

- inconsistent case categories and priorities;
- unclear ownership and limited status visibility;
- weak evidence of partner follow-up and resubmission;
- incomplete audit history;
- unreliable backlog, ageing, and SLA reporting.

The proposed system centralizes each incident as a data-quality case with a partner, reporting week, source file, issue type, owner team, priority, lifecycle status, SLA, status history, and closure decision.

### Concrete workflow example

A weekly sales file from the synthetic partner **Atlas Retail** is received. Validation detects missing store data and an unusual sales movement. A high-priority case is registered against the affected reporting week and source file. Data Quality Operations investigates the anomaly, Partner Support coordinates a corrected file where required, the delivery is revalidated, and the case is resolved or rejected with a complete audit trail.

```mermaid
flowchart TD
    A[Scheduled partner delivery] --> B[Validation detects an issue]
    B --> C[Register and classify case]
    C --> D[Assign owner, priority, and SLA]
    D --> E[Investigate and coordinate correction]
    E --> F[Receive correction or resubmission]
    F --> G[Revalidate source data]
    G --> H{Issue resolved?}
    H -->|Yes| I[Close case and update KPIs]
    H -->|No| J[Escalate, continue, or reject]
```

## Scope boundary

This project is a **process-support and case-management design**. It is not a full retail ingestion platform or a market-measurement product.

In scope:

- case intake, classification, routing, and lifecycle management;
- synthetic retail partner, reporting-week, and source-file context;
- status history, closure decisions, and SLA monitoring;
- relational schema, data dictionary, analytical extract, and SQL KPIs;
- reproducible data validation, tests, and CI.

Out of scope:

- actual file transfer and production ingestion pipelines;
- market-share, pricing, or consumer-insight calculations;
- live retailer or employer data;
- production authentication, notifications, APIs, and deployment;
- a completed Power BI artifact.

## Implemented components

### Relational data model

The MySQL/MariaDB-compatible schema includes:

- users, operational teams, data partners, case types, and statuses;
- data-quality cases and status history;
- closure decisions;
- validation-run metadata and detected data-quality issues.

The schema is available in [`Database/digital_process_support_schema.sql`](Database/digital_process_support_schema.sql). Operational monitoring queries are in [`Database/analytics_queries.sql`](Database/analytics_queries.sql), and the aligned field definitions are in [`Database/Data_Dictionary.xlsx`](Database/Data_Dictionary.xlsx).

### Synthetic analytical dataset

[`data/sample_cases.csv`](data/sample_cases.csv) contains 120 deterministic synthetic cases with:

- fictional data partner, reporting week, and source filename;
- owner team and governed issue type;
- priority and lifecycle status;
- opened and closed timestamps;
- resolution hours and SLA threshold.

The partner names, analyst references, filenames, dates, and performance results are generated solely for this portfolio project.

### Data-quality validation

The validator checks:

- unique case identifiers and required columns;
- allowed priority, status, partner, and team values;
- valid team and issue-type combinations;
- SLA values aligned with the governed issue-type reference;
- ISO reporting weeks and synthetic filename consistency;
- closure dates for terminal cases;
- chronological and resolution-hour consistency;
- SLA breaches as operational warnings.

Generate, validate, and test the project:

```bash
python3 src/generate_sample_data.py
python3 src/validate_dataset.py data/sample_cases.csv \
  --json-output reports/data_quality_summary.json
python3 -m unittest discover -s tests -v
```

GitHub Actions runs the tests and validator on every push and pull request.

## Reporting scope

The dataset and SQL queries support:

- total case volume and current backlog;
- cases by partner, issue type, team, priority, and status;
- average resolution time;
- SLA compliance rate;
- monthly opened and resolved throughput;
- overdue cases and validation exceptions.

A Power BI dashboard remains a planned extension. It will only be marked complete when a reproducible report source, documented measures, screenshots, and reconciliation evidence are committed.

## Repository structure

```text
Database/       SQL schema, analytical queries, and data dictionary
Diagrams/       Editable process, use-case, and ERD sources plus PNG exports
Requirements/   Business requirements, functional requirements, and use cases
Report/         Current project report in DOCX and PDF
data/           Deterministic synthetic case data
docs/           Requirements-to-implementation traceability
reports/        Generated validation summary
src/            Data generation and validation scripts
tests/          Automated validation tests
.github/        Continuous-integration workflow
```

## Design documentation

- [`Requirements/Business_Requirements_Document.docx`](Requirements/Business_Requirements_Document.docx)
- [`Requirements/Functional_Requirements_Specification.docx`](Requirements/Functional_Requirements_Specification.docx)
- [`Requirements/Use_Case_Details.docx`](Requirements/Use_Case_Details.docx)
- [`docs/TRACEABILITY.md`](docs/TRACEABILITY.md)
- [`Report/Digital_Process_Support_Project_Report.pdf`](Report/Digital_Process_Support_Project_Report.pdf)

## Interview-ready summary

> I redesigned a fragmented email-and-Excel workflow used to manage data-quality incidents in scheduled retail partner deliveries. I translated the business process into requirements and use cases, modelled the relational database and audit trail, generated a synthetic case dataset, implemented Python quality controls and unit tests, and prepared SQL KPIs for backlog, resolution time, and SLA monitoring. The business scenario is fictional and the repository contains no employer or client information.

Suggested CV bullet:

> Designed a process-support and data-quality case-management system for a fictional retail intelligence provider, including requirements, workflow modelling, relational database design, synthetic data, Python validation, SQL KPIs, and automated testing.

## Author

**Panagiotis Zois**<br>
Senior Data Management Analyst, MSc ICT<br>
Focus: Data Operations, Data Quality, BI, SQL, and Process Automation

[LinkedIn](https://www.linkedin.com/in/panagiotiszois)

## License

This project is available under the MIT License.
