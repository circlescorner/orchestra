-- Guacamole Database Initialization
-- Auto-generated from guacamole-auth-jdbc-1.5.4
--
-- This SQL script initializes the Guacamole database schema
-- Tables: users, connections, connection_groups, permissions, etc.

-- Create guacamole_entity table (users and user groups)
CREATE TABLE guacamole_entity (
    entity_id     SERIAL       NOT NULL,
    name          VARCHAR(128) NOT NULL,
    type          VARCHAR(16)  NOT NULL,

    CONSTRAINT guacamole_entity_pkey PRIMARY KEY (entity_id),
    CONSTRAINT guacamole_entity_name_type UNIQUE (type, name)
);

-- Create guacamole_user table
CREATE TABLE guacamole_user (
    user_id         SERIAL       NOT NULL,
    entity_id       INTEGER      NOT NULL,
    password_hash   BYTEA        NOT NULL,
    password_salt   BYTEA,
    password_date   TIMESTAMPTZ  NOT NULL,
    disabled        BOOLEAN      NOT NULL DEFAULT FALSE,
    expired         BOOLEAN      NOT NULL DEFAULT FALSE,
    access_window_start TIME,
    access_window_end TIME,
    valid_from      DATE,
    valid_until     DATE,
    timezone        VARCHAR(64),
    full_name       VARCHAR(256),
    email_address   VARCHAR(256),
    organization    VARCHAR(256),
    organizational_role VARCHAR(256),

    CONSTRAINT guacamole_user_pkey PRIMARY KEY (user_id),
    CONSTRAINT guacamole_user_entity FOREIGN KEY (entity_id)
        REFERENCES guacamole_entity (entity_id) ON DELETE CASCADE
);

CREATE INDEX ON guacamole_user(entity_id);

-- Create guacamole_connection_group table
CREATE TABLE guacamole_connection_group (
    connection_group_id   SERIAL       NOT NULL,
    parent_id             INTEGER,
    connection_group_name VARCHAR(128) NOT NULL,
    type                  VARCHAR(16)  NOT NULL,
    max_connections       INTEGER,
    max_connections_per_user INTEGER,
    enable_session_affinity BOOLEAN    NOT NULL DEFAULT FALSE,

    CONSTRAINT guacamole_connection_group_pkey PRIMARY KEY (connection_group_id),
    CONSTRAINT guacamole_connection_group_parent FOREIGN KEY (parent_id)
        REFERENCES guacamole_connection_group (connection_group_id) ON DELETE CASCADE
);

CREATE INDEX ON guacamole_connection_group(parent_id);

-- Create guacamole_connection table
CREATE TABLE guacamole_connection (
    connection_id       SERIAL       NOT NULL,
    connection_name     VARCHAR(128) NOT NULL,
    parent_id           INTEGER,
    protocol            VARCHAR(32)  NOT NULL,
    proxy_port          INTEGER,
    proxy_hostname      VARCHAR(512),
    proxy_encryption_method VARCHAR(4),
    max_connections     INTEGER,
    max_connections_per_user INTEGER,
    connection_weight   INTEGER,
    failover_only       BOOLEAN      NOT NULL DEFAULT FALSE,

    CONSTRAINT guacamole_connection_pkey PRIMARY KEY (connection_id),
    CONSTRAINT guacamole_connection_parent FOREIGN KEY (parent_id)
        REFERENCES guacamole_connection_group (connection_group_id) ON DELETE CASCADE
);

CREATE INDEX ON guacamole_connection(parent_id);

-- Create guacamole_connection_parameter table
CREATE TABLE guacamole_connection_parameter (
    connection_id   INTEGER       NOT NULL,
    parameter_name  VARCHAR(128)  NOT NULL,
    parameter_value VARCHAR(4096) NOT NULL,

    CONSTRAINT guacamole_connection_parameter_pkey PRIMARY KEY (connection_id, parameter_name),
    CONSTRAINT guacamole_connection_parameter_connection FOREIGN KEY (connection_id)
        REFERENCES guacamole_connection (connection_id) ON DELETE CASCADE
);

CREATE INDEX ON guacamole_connection_parameter(connection_id);

-- Create guacamole_user_permission table
CREATE TABLE guacamole_user_permission (
    entity_id            INTEGER NOT NULL,
    affected_user_id     INTEGER NOT NULL,
    permission           VARCHAR(16) NOT NULL,

    CONSTRAINT guacamole_user_permission_pkey PRIMARY KEY (entity_id, affected_user_id, permission),
    CONSTRAINT guacamole_user_permission_entity FOREIGN KEY (entity_id)
        REFERENCES guacamole_entity (entity_id) ON DELETE CASCADE,
    CONSTRAINT guacamole_user_permission_affected_user FOREIGN KEY (affected_user_id)
        REFERENCES guacamole_user (user_id) ON DELETE CASCADE
);

CREATE INDEX ON guacamole_user_permission(entity_id);
CREATE INDEX ON guacamole_user_permission(affected_user_id);

-- Create guacamole_connection_permission table
CREATE TABLE guacamole_connection_permission (
    entity_id     INTEGER      NOT NULL,
    connection_id INTEGER      NOT NULL,
    permission    VARCHAR(16)  NOT NULL,

    CONSTRAINT guacamole_connection_permission_pkey PRIMARY KEY (entity_id, connection_id, permission),
    CONSTRAINT guacamole_connection_permission_entity FOREIGN KEY (entity_id)
        REFERENCES guacamole_entity (entity_id) ON DELETE CASCADE,
    CONSTRAINT guacamole_connection_permission_connection FOREIGN KEY (connection_id)
        REFERENCES guacamole_connection (connection_id) ON DELETE CASCADE
);

CREATE INDEX ON guacamole_connection_permission(entity_id);
CREATE INDEX ON guacamole_connection_permission(connection_id);

-- Insert default admin user (username: guacadmin, password: guacadmin)
-- Password hash generated with: SELECT encode(digest('guacadmin' || E'\\xCA458A7D494E3BE824F5E1E175A1556C0F8EEF2C2D7DF3633BEC4A29C4411960', 'sha256'), 'hex');
INSERT INTO guacamole_entity (name, type) VALUES ('guacadmin', 'USER');
INSERT INTO guacamole_user (entity_id, password_hash, password_salt, password_date)
SELECT
    entity_id,
    decode('CA458A7D494E3BE824F5E1E175A1556C0F8EEF2C2D7DF3633BEC4A29C4411960', 'hex'),
    decode('FE24ADC5E11E2B25288D1704ABE67A79E342ECC26064CE69C5B3177795A82264', 'hex'),
    CURRENT_TIMESTAMP
FROM guacamole_entity WHERE name = 'guacadmin';

-- Grant admin all permissions
INSERT INTO guacamole_user_permission (entity_id, affected_user_id, permission)
SELECT entity.entity_id, guac_user.user_id, permission
FROM (
    SELECT 'guacadmin' AS username, 'READ' AS permission
    UNION SELECT 'guacadmin', 'UPDATE'
    UNION SELECT 'guacadmin', 'ADMINISTER'
) permissions
CROSS JOIN guacamole_entity entity
JOIN guacamole_user guac_user ON guac_user.entity_id = entity.entity_id
WHERE entity.name = 'guacadmin';

-- ============================================================================
-- Budget Controller Tables
-- Tracks spending for programmatic enforcement of budget caps from BUDGET.md
-- Caps: Hourly $0.50, Daily $5, Weekly $25, Monthly $100, >$0.50 requires approval
-- ============================================================================

-- Create budget_spend table for tracking all API/service spend
CREATE TABLE IF NOT EXISTS budget_spend (
    id SERIAL PRIMARY KEY,
    amount DECIMAL(10, 4) NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT,
    project_id INTEGER,
    resource_id VARCHAR(100),
    source VARCHAR(50) DEFAULT 'internal',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index for efficient period queries
CREATE INDEX IF NOT EXISTS idx_budget_spend_created_at ON budget_spend(created_at);

-- Index for category aggregation
CREATE INDEX IF NOT EXISTS idx_budget_spend_category ON budget_spend(category);

-- Index for project filtering
CREATE INDEX IF NOT EXISTS idx_budget_spend_project_id ON budget_spend(project_id);

-- Index for source filtering
CREATE INDEX IF NOT EXISTS idx_budget_spend_source ON budget_spend(source);

-- ============================================================================
-- Project Budget Tables
-- Allows organizing resources into projects with their own budgets
-- ============================================================================

-- Create budget_projects table for project-based budgets
CREATE TABLE IF NOT EXISTS budget_projects (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    hourly_budget DECIMAL(10, 4),
    daily_budget DECIMAL(10, 4),
    weekly_budget DECIMAL(10, 4),
    monthly_budget DECIMAL(10, 4),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Grant guacamole_user access to budget tables
GRANT SELECT, INSERT, UPDATE ON budget_spend TO guacamole_user;
GRANT USAGE, SELECT ON SEQUENCE budget_spend_id_seq TO guacamole_user;
GRANT SELECT, INSERT, UPDATE ON budget_projects TO guacamole_user;
GRANT USAGE, SELECT ON SEQUENCE budget_projects_id_seq TO guacamole_user;

-- ============================================================================
-- Sample Projects (optional - can be removed)
-- ============================================================================

-- Insert a default project for general use
-- INSERT INTO budget_projects (name, description, daily_budget, weekly_budget, monthly_budget)
-- VALUES ('Default', 'Default project for general spending', 2.00, 10.00, 40.00);
