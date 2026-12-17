-- Digital Process Support System
-- MySQL / MariaDB compatible operational data model
-- Author: Panagiotis Zois, Senior Data Management Analyst | MSc ICT

CREATE DATABASE IF NOT EXISTS digital_process_support
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE digital_process_support;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS data_quality_issues;
DROP TABLE IF EXISTS etl_runs;
DROP TABLE IF EXISTS approvals;
DROP TABLE IF EXISTS request_status_history;
DROP TABLE IF EXISTS requests;
DROP TABLE IF EXISTS statuses;
DROP TABLE IF EXISTS request_types;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE users (
  user_id           BIGINT AUTO_INCREMENT PRIMARY KEY,
  external_user_ref VARCHAR(40) NOT NULL UNIQUE,
  full_name         VARCHAR(120) NOT NULL,
  email             VARCHAR(160) NOT NULL UNIQUE,
  role              ENUM('REQUESTER','PROCESSOR','SUPERVISOR','ADMIN') NOT NULL,
  created_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE departments (
  department_id   INT AUTO_INCREMENT PRIMARY KEY,
  department_code VARCHAR(20) NOT NULL UNIQUE,
  department_name VARCHAR(100) NOT NULL UNIQUE,
  active_flag     BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB;

CREATE TABLE request_types (
  request_type_id   INT AUTO_INCREMENT PRIMARY KEY,
  request_type_code VARCHAR(30) NOT NULL UNIQUE,
  request_type_name VARCHAR(100) NOT NULL,
  default_sla_hours INT NOT NULL,
  active_flag       BOOLEAN NOT NULL DEFAULT TRUE,
  CONSTRAINT chk_request_type_sla CHECK (default_sla_hours > 0)
) ENGINE=InnoDB;

CREATE TABLE statuses (
  status_id   INT AUTO_INCREMENT PRIMARY KEY,
  status_code VARCHAR(30) NOT NULL UNIQUE,
  status_name VARCHAR(60) NOT NULL,
  is_terminal BOOLEAN NOT NULL DEFAULT FALSE
) ENGINE=InnoDB;

CREATE TABLE requests (
  request_id        BIGINT AUTO_INCREMENT PRIMARY KEY,
  requester_id      BIGINT NOT NULL,
  department_id     INT NOT NULL,
  request_type_id   INT NOT NULL,
  priority          ENUM('LOW','MEDIUM','HIGH','URGENT') NOT NULL DEFAULT 'MEDIUM',
  description       TEXT NOT NULL,
  submitted_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  resolved_at       DATETIME NULL,
  current_status_id INT NOT NULL,
  source_system     VARCHAR(50) NOT NULL DEFAULT 'PORTFOLIO_SIMULATION',
  created_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

  CONSTRAINT fk_requests_requester
    FOREIGN KEY (requester_id) REFERENCES users(user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_requests_department
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_requests_type
    FOREIGN KEY (request_type_id) REFERENCES request_types(request_type_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_requests_status
    FOREIGN KEY (current_status_id) REFERENCES statuses(status_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_requests_resolution
    CHECK (resolved_at IS NULL OR resolved_at >= submitted_at),

  INDEX idx_requests_submitted_at (submitted_at),
  INDEX idx_requests_status (current_status_id),
  INDEX idx_requests_department (department_id),
  INDEX idx_requests_priority (priority)
) ENGINE=InnoDB;

CREATE TABLE request_status_history (
  status_event_id    BIGINT AUTO_INCREMENT PRIMARY KEY,
  request_id         BIGINT NOT NULL,
  status_id          INT NOT NULL,
  changed_by_user_id BIGINT NOT NULL,
  changed_at         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  comments           TEXT NULL,

  CONSTRAINT fk_history_request
    FOREIGN KEY (request_id) REFERENCES requests(request_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_history_status
    FOREIGN KEY (status_id) REFERENCES statuses(status_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_history_changed_by
    FOREIGN KEY (changed_by_user_id) REFERENCES users(user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,

  INDEX idx_history_request_date (request_id, changed_at)
) ENGINE=InnoDB;

CREATE TABLE approvals (
  approval_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  request_id  BIGINT NOT NULL,
  decided_by  BIGINT NOT NULL,
  decision    ENUM('APPROVED','REJECTED') NOT NULL,
  decision_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  comments    TEXT NULL,

  CONSTRAINT fk_approvals_request
    FOREIGN KEY (request_id) REFERENCES requests(request_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_approvals_decided_by
    FOREIGN KEY (decided_by) REFERENCES users(user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,

  INDEX idx_approvals_request_date (request_id, decision_at)
) ENGINE=InnoDB;

CREATE TABLE etl_runs (
  run_id         BIGINT AUTO_INCREMENT PRIMARY KEY,
  source_file    VARCHAR(255) NOT NULL,
  started_at     DATETIME NOT NULL,
  completed_at   DATETIME NULL,
  rows_received  INT NOT NULL DEFAULT 0,
  rows_accepted  INT NOT NULL DEFAULT 0,
  rows_rejected  INT NOT NULL DEFAULT 0,
  run_status     ENUM('RUNNING','SUCCEEDED','FAILED') NOT NULL DEFAULT 'RUNNING',
  error_message  TEXT NULL,
  CONSTRAINT chk_etl_row_counts CHECK (
    rows_received >= 0 AND rows_accepted >= 0 AND rows_rejected >= 0
  )
) ENGINE=InnoDB;

CREATE TABLE data_quality_issues (
  issue_id      BIGINT AUTO_INCREMENT PRIMARY KEY,
  run_id        BIGINT NOT NULL,
  request_id    BIGINT NULL,
  rule_code     VARCHAR(50) NOT NULL,
  severity      ENUM('WARNING','ERROR') NOT NULL,
  issue_message VARCHAR(500) NOT NULL,
  detected_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

  CONSTRAINT fk_dq_run
    FOREIGN KEY (run_id) REFERENCES etl_runs(run_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_dq_request
    FOREIGN KEY (request_id) REFERENCES requests(request_id)
    ON UPDATE CASCADE ON DELETE SET NULL,

  INDEX idx_dq_run_severity (run_id, severity),
  INDEX idx_dq_rule (rule_code)
) ENGINE=InnoDB;

INSERT INTO departments (department_code, department_name) VALUES
  ('PEOPLE_OPS', 'People Operations'),
  ('IT_SUPPORT', 'IT Support'),
  ('FINANCE_OPS', 'Finance Operations'),
  ('FACILITIES', 'Facilities');

INSERT INTO request_types (request_type_code, request_type_name, default_sla_hours) VALUES
  ('EMPLOYMENT_LETTER', 'Employment letter', 72),
  ('SYSTEM_ACCESS', 'System access', 24),
  ('EXPENSE_QUERY', 'Expense query', 48),
  ('WORKPLACE_SUPPORT', 'Workplace support', 120),
  ('POLICY_CLARIFICATION', 'Policy clarification', 72);

INSERT INTO statuses (status_code, status_name, is_terminal) VALUES
  ('SUBMITTED', 'Submitted', FALSE),
  ('IN_PROGRESS', 'In Progress', FALSE),
  ('COMPLETED', 'Completed', TRUE),
  ('REJECTED', 'Rejected', TRUE);

INSERT INTO users (external_user_ref, full_name, email, role) VALUES
  ('REQ-0001', 'Sample Requester', 'requester@example.test', 'REQUESTER'),
  ('OPS-0001', 'Sample Processor', 'processor@example.test', 'PROCESSOR'),
  ('SUP-0001', 'Sample Supervisor', 'supervisor@example.test', 'SUPERVISOR');
