-- Digital Process Support System
-- Data Quality Case Management for a fictional retail market intelligence provider
-- MySQL / MariaDB compatible operational data model
-- Author: Panagiotis Zois, Senior Data Management Analyst | MSc ICT

CREATE DATABASE IF NOT EXISTS digital_process_support
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE digital_process_support;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS data_quality_issues;
DROP TABLE IF EXISTS validation_runs;
DROP TABLE IF EXISTS closure_decisions;
DROP TABLE IF EXISTS case_status_history;
DROP TABLE IF EXISTS cases;
DROP TABLE IF EXISTS statuses;
DROP TABLE IF EXISTS case_types;
DROP TABLE IF EXISTS operational_teams;
DROP TABLE IF EXISTS data_partners;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE users (
  user_id           BIGINT AUTO_INCREMENT PRIMARY KEY,
  external_user_ref VARCHAR(40) NOT NULL UNIQUE,
  full_name         VARCHAR(120) NOT NULL,
  email             VARCHAR(160) NOT NULL UNIQUE,
  role              ENUM('ANALYST','PROCESS_OWNER','PARTNER_SUPPORT','ADMIN') NOT NULL,
  created_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE data_partners (
  data_partner_id     INT AUTO_INCREMENT PRIMARY KEY,
  partner_code        VARCHAR(20) NOT NULL UNIQUE,
  partner_name        VARCHAR(120) NOT NULL UNIQUE,
  delivery_frequency  ENUM('WEEKLY','MONTHLY') NOT NULL DEFAULT 'WEEKLY',
  active_flag         BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB;

CREATE TABLE operational_teams (
  team_id     INT AUTO_INCREMENT PRIMARY KEY,
  team_code   VARCHAR(30) NOT NULL UNIQUE,
  team_name   VARCHAR(100) NOT NULL UNIQUE,
  active_flag BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB;

CREATE TABLE case_types (
  case_type_id      INT AUTO_INCREMENT PRIMARY KEY,
  case_type_code    VARCHAR(40) NOT NULL UNIQUE,
  case_type_name    VARCHAR(120) NOT NULL,
  default_sla_hours INT NOT NULL,
  active_flag       BOOLEAN NOT NULL DEFAULT TRUE,
  CONSTRAINT chk_case_type_sla CHECK (default_sla_hours > 0)
) ENGINE=InnoDB;

CREATE TABLE statuses (
  status_id   INT AUTO_INCREMENT PRIMARY KEY,
  status_code VARCHAR(30) NOT NULL UNIQUE,
  status_name VARCHAR(60) NOT NULL,
  is_terminal BOOLEAN NOT NULL DEFAULT FALSE
) ENGINE=InnoDB;

CREATE TABLE cases (
  case_id           BIGINT AUTO_INCREMENT PRIMARY KEY,
  opened_by_user_id BIGINT NOT NULL,
  data_partner_id   INT NOT NULL,
  owner_team_id     INT NOT NULL,
  case_type_id      INT NOT NULL,
  reporting_week    DATE NOT NULL,
  source_file_name  VARCHAR(255) NOT NULL,
  priority          ENUM('LOW','MEDIUM','HIGH','URGENT') NOT NULL DEFAULT 'MEDIUM',
  description       TEXT NOT NULL,
  opened_at         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  closed_at         DATETIME NULL,
  current_status_id INT NOT NULL,
  source_system     VARCHAR(50) NOT NULL DEFAULT 'PORTFOLIO_SIMULATION',
  created_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

  CONSTRAINT fk_cases_opened_by
    FOREIGN KEY (opened_by_user_id) REFERENCES users(user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_cases_partner
    FOREIGN KEY (data_partner_id) REFERENCES data_partners(data_partner_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_cases_owner_team
    FOREIGN KEY (owner_team_id) REFERENCES operational_teams(team_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_cases_type
    FOREIGN KEY (case_type_id) REFERENCES case_types(case_type_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_cases_status
    FOREIGN KEY (current_status_id) REFERENCES statuses(status_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_cases_closure
    CHECK (closed_at IS NULL OR closed_at >= opened_at),

  INDEX idx_cases_opened_at (opened_at),
  INDEX idx_cases_status (current_status_id),
  INDEX idx_cases_partner_week (data_partner_id, reporting_week),
  INDEX idx_cases_owner_team (owner_team_id),
  INDEX idx_cases_priority (priority)
) ENGINE=InnoDB;

CREATE TABLE case_status_history (
  status_event_id    BIGINT AUTO_INCREMENT PRIMARY KEY,
  case_id            BIGINT NOT NULL,
  status_id          INT NOT NULL,
  changed_by_user_id BIGINT NOT NULL,
  changed_at         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  comments           TEXT NULL,

  CONSTRAINT fk_case_history_case
    FOREIGN KEY (case_id) REFERENCES cases(case_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_case_history_status
    FOREIGN KEY (status_id) REFERENCES statuses(status_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_case_history_changed_by
    FOREIGN KEY (changed_by_user_id) REFERENCES users(user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,

  INDEX idx_case_history_date (case_id, changed_at)
) ENGINE=InnoDB;

CREATE TABLE closure_decisions (
  closure_decision_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  case_id             BIGINT NOT NULL,
  decided_by_user_id  BIGINT NOT NULL,
  outcome             ENUM('RESOLVED','REJECTED') NOT NULL,
  decided_at          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  comments            TEXT NULL,

  CONSTRAINT fk_closure_case
    FOREIGN KEY (case_id) REFERENCES cases(case_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_closure_decided_by
    FOREIGN KEY (decided_by_user_id) REFERENCES users(user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,

  INDEX idx_closure_case_date (case_id, decided_at)
) ENGINE=InnoDB;

CREATE TABLE validation_runs (
  validation_run_id INT AUTO_INCREMENT PRIMARY KEY,
  data_partner_id   INT NOT NULL,
  reporting_week    DATE NOT NULL,
  source_file_name  VARCHAR(255) NOT NULL,
  started_at        DATETIME NOT NULL,
  completed_at      DATETIME NULL,
  rows_received     INT NOT NULL DEFAULT 0,
  rows_accepted     INT NOT NULL DEFAULT 0,
  rows_rejected     INT NOT NULL DEFAULT 0,
  run_status        ENUM('RUNNING','SUCCEEDED','FAILED') NOT NULL DEFAULT 'RUNNING',
  error_message     TEXT NULL,

  CONSTRAINT fk_validation_run_partner
    FOREIGN KEY (data_partner_id) REFERENCES data_partners(data_partner_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_validation_run_dates
    CHECK (completed_at IS NULL OR completed_at >= started_at),
  CONSTRAINT chk_validation_run_counts CHECK (
    rows_received >= 0 AND rows_accepted >= 0 AND rows_rejected >= 0
  ),

  INDEX idx_validation_partner_week (data_partner_id, reporting_week)
) ENGINE=InnoDB;

CREATE TABLE data_quality_issues (
  issue_id          BIGINT AUTO_INCREMENT PRIMARY KEY,
  validation_run_id INT NOT NULL,
  case_id           BIGINT NULL,
  rule_code         VARCHAR(50) NOT NULL,
  severity          ENUM('WARNING','ERROR') NOT NULL,
  issue_message     VARCHAR(500) NOT NULL,
  detected_at       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

  CONSTRAINT fk_dq_validation_run
    FOREIGN KEY (validation_run_id) REFERENCES validation_runs(validation_run_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_dq_case
    FOREIGN KEY (case_id) REFERENCES cases(case_id)
    ON UPDATE CASCADE ON DELETE SET NULL,

  INDEX idx_dq_run_severity (validation_run_id, severity),
  INDEX idx_dq_rule (rule_code)
) ENGINE=InnoDB;

-- All seed values are fictional and exist only for this portfolio case study.
INSERT INTO data_partners (partner_code, partner_name, delivery_frequency) VALUES
  ('ATL', 'Atlas Retail', 'WEEKLY'),
  ('BCN', 'Beacon Market', 'WEEKLY'),
  ('CDR', 'Cedar Stores', 'WEEKLY'),
  ('DLT', 'Delta Shop Network', 'WEEKLY');

INSERT INTO operational_teams (team_code, team_name) VALUES
  ('DATA_INTAKE_OPS', 'Data Intake Operations'),
  ('DATA_QUALITY_OPS', 'Data Quality Operations'),
  ('REFERENCE_DATA_OPS', 'Reference Data Operations'),
  ('PARTNER_SUPPORT', 'Partner Support');

INSERT INTO case_types (case_type_code, case_type_name, default_sla_hours) VALUES
  ('LATE_DELIVERY', 'Late Delivery', 12),
  ('SCHEMA_MISMATCH', 'Schema Mismatch', 24),
  ('MISSING_STORE_DATA', 'Missing Store Data', 24),
  ('DUPLICATE_RECORDS', 'Duplicate Records', 24),
  ('UNEXPECTED_SALES_MOVEMENT', 'Unexpected Sales Movement', 12),
  ('UNKNOWN_PRODUCT_CODES', 'Unknown Product Codes', 36),
  ('REFERENCE_DATA_MISMATCH', 'Reference Data Mismatch', 48),
  ('REPEATED_SUBMISSION_FAILURE', 'Repeated Submission Failure', 24);

INSERT INTO statuses (status_code, status_name, is_terminal) VALUES
  ('OPEN', 'Open', FALSE),
  ('IN_INVESTIGATION', 'In Investigation', FALSE),
  ('AWAITING_PARTNER', 'Awaiting Partner', FALSE),
  ('RESOLVED', 'Resolved', TRUE),
  ('REJECTED', 'Rejected', TRUE);

INSERT INTO users (external_user_ref, full_name, email, role) VALUES
  ('ANL-0001', 'Sample Data Analyst', 'analyst@example.test', 'ANALYST'),
  ('OWN-0001', 'Sample Process Owner', 'owner@example.test', 'PROCESS_OWNER'),
  ('PSU-0001', 'Sample Partner Support User', 'partner.support@example.test', 'PARTNER_SUPPORT');
