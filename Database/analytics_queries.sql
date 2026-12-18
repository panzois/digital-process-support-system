-- Operational KPI queries for the Digital Process Support System.
-- Business context: synthetic data-quality cases for scheduled retail partner deliveries.
-- Run after creating and loading the operational schema.

-- Case volume by current status.
SELECT s.status_name, COUNT(*) AS case_count
FROM cases c
JOIN statuses s ON s.status_id = c.current_status_id
GROUP BY s.status_name
ORDER BY case_count DESC;

-- Current backlog by owner team and priority.
SELECT
  ot.team_name,
  c.priority,
  COUNT(*) AS backlog_count
FROM cases c
JOIN operational_teams ot ON ot.team_id = c.owner_team_id
JOIN statuses s ON s.status_id = c.current_status_id
WHERE s.is_terminal = FALSE
GROUP BY ot.team_name, c.priority
ORDER BY ot.team_name, backlog_count DESC;

-- Open cases by data partner and reporting week.
SELECT
  dp.partner_name,
  c.reporting_week,
  COUNT(*) AS open_case_count
FROM cases c
JOIN data_partners dp ON dp.data_partner_id = c.data_partner_id
JOIN statuses s ON s.status_id = c.current_status_id
WHERE s.is_terminal = FALSE
GROUP BY dp.partner_name, c.reporting_week
ORDER BY c.reporting_week DESC, open_case_count DESC;

-- Average resolution hours for terminal cases.
SELECT
  ot.team_name,
  ROUND(AVG(TIMESTAMPDIFF(MINUTE, c.opened_at, c.closed_at)) / 60, 2)
    AS average_resolution_hours
FROM cases c
JOIN operational_teams ot ON ot.team_id = c.owner_team_id
WHERE c.closed_at IS NOT NULL
GROUP BY ot.team_name
ORDER BY average_resolution_hours DESC;

-- SLA compliance by issue type.
SELECT
  ct.case_type_name,
  COUNT(*) AS resolved_cases,
  SUM(
    TIMESTAMPDIFF(HOUR, c.opened_at, c.closed_at) <= ct.default_sla_hours
  ) AS within_sla,
  ROUND(
    100 * AVG(
      TIMESTAMPDIFF(HOUR, c.opened_at, c.closed_at) <= ct.default_sla_hours
    ),
    1
  ) AS sla_compliance_pct
FROM cases c
JOIN case_types ct ON ct.case_type_id = c.case_type_id
WHERE c.closed_at IS NOT NULL
GROUP BY ct.case_type_name
ORDER BY sla_compliance_pct DESC;

-- Monthly opened and resolved volume.
SELECT
  DATE_FORMAT(c.opened_at, '%Y-%m') AS opened_month,
  COUNT(*) AS opened_cases,
  SUM(c.closed_at IS NOT NULL) AS resolved_or_rejected_cases
FROM cases c
GROUP BY DATE_FORMAT(c.opened_at, '%Y-%m')
ORDER BY opened_month;

-- Source-data quality issues by rule and severity.
SELECT
  dqi.severity,
  dqi.rule_code,
  COUNT(*) AS issue_count
FROM data_quality_issues dqi
GROUP BY dqi.severity, dqi.rule_code
ORDER BY dqi.severity DESC, issue_count DESC;
