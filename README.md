# Digital Process Support System

Data operations and workflow-monitoring case study built with synthetic data. The project demonstrates how operational requests can be captured, validated, stored, audited, and prepared for business intelligence reporting.

> Portfolio project only. It is not connected to an employer, production system, or proprietary dataset.

## Project status

| Area | Status |
|---|---|
| Business and functional requirements | Complete |
| Process and use-case modelling | Complete |
| Relational database design | Complete |
| Synthetic analytical dataset | Complete |
| Automated data-quality validation | Complete |
| SQL KPI queries | Complete |
| Power BI dashboard | Planned extension |
| Production application and deployment | Out of scope |

The repository contains a working data layer and validation workflow. It does **not** claim to be a deployed enterprise application.

## Business problem

Internal service requests are often handled through email and manual files. This creates inconsistent classifications, limited status visibility, weak auditability, and difficulty measuring processing performance.

The proposed system provides a structured workflow for:

- submitting and classifying requests;
- assigning departments and priorities;
- recording status history and approval decisions;
- identifying invalid or incomplete records;
- monitoring volume, backlog, processing time, and SLA performance.

## Data workflow

```mermaid
flowchart LR
    A[Synthetic request data] --> B[Python validation]
    B --> C[SQL operational model]
    C --> D[Quality and audit records]
    D --> E[BI-ready reporting layer]
```

## Implemented components

### Data model

The MySQL/MariaDB-compatible schema includes:

- users, departments, request types, and statuses;
- operational requests and status history;
- approval decisions;
- ETL run logging;
- data-quality issue logging.

The schema is available in [`Database/digital_process_support_schema.sql`](Database/digital_process_support_schema.sql). KPI and operational monitoring queries are in [`Database/analytics_queries.sql`](Database/analytics_queries.sql).

### Synthetic dataset

[`data/sample_requests.csv`](data/sample_requests.csv) contains 120 deterministic synthetic requests with:

- department and request type;
- priority and lifecycle status;
- submission and decision timestamps;
- processing hours;
- SLA thresholds suitable for operational reporting.

No real personal, university, customer, retailer, or employer data is used.

### Data-quality validation

The validator checks:

- unique request identifiers;
- required fields and allowed values;
- valid lifecycle status and priority values;
- valid department and request-type combinations;
- SLA values aligned with the governed request-type reference;
- decision dates for terminal requests;
- chronological consistency;
- processing-hour consistency;
- SLA breaches as operational warnings.

Run the validation:

```bash
python3 src/validate_dataset.py data/sample_requests.csv --json-output reports/data_quality_summary.json
```

Run the automated tests:

```bash
python3 -m unittest discover -s tests -v
```

GitHub Actions runs both checks on every push and pull request.

## Reporting scope

The dataset and SQL queries support the following KPIs:

- total request volume;
- current backlog;
- average processing time;
- SLA compliance rate;
- requests by department, priority, and status;
- monthly throughput;
- data-quality exception count.

A Power BI dashboard is a planned extension. No dashboard is presented as complete until the actual report, measures, and screenshots are committed.

## Repository structure

```text
Database/       SQL schema, analytical queries, and data dictionary
Diagrams/       Editable process, use-case, and ERD sources plus PNG exports
Requirements/   Business requirements, functional requirements, and use cases
Report/         Current project report in DOCX and PDF
data/           Synthetic sample data
docs/           Requirements-to-implementation traceability
reports/        Generated data-quality summary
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

## Scope and limitations

This is a portfolio case study focused on systems analysis, data operations, SQL, data quality, and reporting readiness. Authentication, notifications, a production backend, and live deployment are intentionally outside the current scope.

## Author

**Panagiotis Zois**<br>
Senior Data Management Analyst, MSc ICT<br>
Focus: Data Operations, Data Quality, BI, SQL, and process automation

[LinkedIn](https://www.linkedin.com/in/panagiotiszois)

## License

This project is available under the MIT License.
