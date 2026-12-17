-- Operational KPI queries for the Digital Process Support System.
-- Run after creating and loading the operational schema.

-- Request volume by current status.
SELECT s.status_name, COUNT(*) AS request_count
FROM requests r
JOIN statuses s ON s.status_id = r.current_status_id
GROUP BY s.status_name
ORDER BY request_count DESC;

-- Current backlog by department and priority.
SELECT
  d.department_name,
  r.priority,
  COUNT(*) AS backlog_count
FROM requests r
JOIN departments d ON d.department_id = r.department_id
JOIN statuses s ON s.status_id = r.current_status_id
WHERE s.is_terminal = FALSE
GROUP BY d.department_name, r.priority
ORDER BY d.department_name, backlog_count DESC;

-- Average processing hours for terminal requests.
SELECT
  d.department_name,
  ROUND(AVG(TIMESTAMPDIFF(MINUTE, r.submitted_at, r.resolved_at)) / 60, 2)
    AS average_processing_hours
FROM requests r
JOIN departments d ON d.department_id = r.department_id
WHERE r.resolved_at IS NOT NULL
GROUP BY d.department_name
ORDER BY average_processing_hours DESC;

-- SLA compliance by request type.
SELECT
  rt.request_type_name,
  COUNT(*) AS resolved_requests,
  SUM(
    TIMESTAMPDIFF(HOUR, r.submitted_at, r.resolved_at) <= rt.default_sla_hours
  ) AS within_sla,
  ROUND(
    100 * AVG(
      TIMESTAMPDIFF(HOUR, r.submitted_at, r.resolved_at) <= rt.default_sla_hours
    ),
    1
  ) AS sla_compliance_pct
FROM requests r
JOIN request_types rt ON rt.request_type_id = r.request_type_id
WHERE r.resolved_at IS NOT NULL
GROUP BY rt.request_type_name
ORDER BY sla_compliance_pct DESC;

-- Monthly submitted and resolved volume.
SELECT
  DATE_FORMAT(r.submitted_at, '%Y-%m') AS submission_month,
  COUNT(*) AS submitted_requests,
  SUM(r.resolved_at IS NOT NULL) AS resolved_requests
FROM requests r
GROUP BY DATE_FORMAT(r.submitted_at, '%Y-%m')
ORDER BY submission_month;

-- Data-quality issues by rule and severity.
SELECT
  dq.severity,
  dq.rule_code,
  COUNT(*) AS issue_count
FROM data_quality_issues dq
GROUP BY dq.severity, dq.rule_code
ORDER BY dq.severity DESC, issue_count DESC;
