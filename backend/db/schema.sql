-- Bespoke AI Copilot — additional tables in the existing bespoke database.
-- All tables prefixed with copilot_ to avoid collisions with brain-managed schema.

-- Phase 1: audit trail

CREATE TABLE IF NOT EXISTS copilot_audit_log (
    id BIGSERIAL PRIMARY KEY,
    session_id TEXT,
    tool_use_id TEXT,
    tool_name TEXT NOT NULL,
    tool_input JSONB,
    tool_output JSONB,
    agent_id TEXT,
    firm_id TEXT NOT NULL DEFAULT 'default',
    duration_ms INTEGER,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_copilot_audit_session ON copilot_audit_log (session_id);
CREATE INDEX IF NOT EXISTS idx_copilot_audit_created ON copilot_audit_log (created_at);
CREATE INDEX IF NOT EXISTS idx_copilot_audit_tool ON copilot_audit_log (tool_name);

-- Phase 2: long-term memory

CREATE TABLE IF NOT EXISTS copilot_memory (
    id BIGSERIAL PRIMARY KEY,
    firm_id TEXT NOT NULL,
    user_id TEXT,
    key TEXT NOT NULL,
    value JSONB NOT NULL,
    memory_type TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (firm_id, key)
);

-- Phase 2: artifact skills (learned document templates)

CREATE TABLE IF NOT EXISTS copilot_skills (
    id BIGSERIAL PRIMARY KEY,
    firm_id TEXT NOT NULL DEFAULT 'default',
    name TEXT NOT NULL,
    artifact_type TEXT NOT NULL DEFAULT 'workflow',
    description TEXT,
    style_profile JSONB,
    parameters JSONB DEFAULT '[]',
    prompt TEXT,
    hints JSONB DEFAULT '[]',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (firm_id, name)
);

-- Phase 4: paper trading

CREATE TABLE IF NOT EXISTS copilot_paper_trades (
    id BIGSERIAL PRIMARY KEY,
    firm_id TEXT NOT NULL,
    client_id TEXT NOT NULL,
    symbol TEXT NOT NULL,
    side TEXT NOT NULL CHECK (side IN ('buy', 'sell')),
    quantity NUMERIC NOT NULL,
    price NUMERIC NOT NULL,
    reasoning TEXT,
    session_id TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS copilot_paper_positions (
    id BIGSERIAL PRIMARY KEY,
    firm_id TEXT NOT NULL,
    client_id TEXT NOT NULL,
    symbol TEXT NOT NULL,
    quantity NUMERIC NOT NULL,
    avg_cost NUMERIC NOT NULL,
    current_price NUMERIC,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (firm_id, client_id, symbol)
);

-- Phase 3: custom tools (agent-created reusable Python functions)

CREATE TABLE IF NOT EXISTS copilot_custom_tools (
    id BIGSERIAL PRIMARY KEY,
    firm_id TEXT NOT NULL DEFAULT 'default',
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    code TEXT NOT NULL,
    parameters JSONB DEFAULT '[]',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (firm_id, name)
);

-- Phase 5: scheduled agents

CREATE TABLE IF NOT EXISTS copilot_scheduled_agents (
    id BIGSERIAL PRIMARY KEY,
    firm_id TEXT NOT NULL DEFAULT 'default',
    name TEXT NOT NULL,
    description TEXT,
    prompt TEXT NOT NULL,
    cron TEXT NOT NULL,
    enabled BOOLEAN NOT NULL DEFAULT true,
    last_run_at TIMESTAMPTZ,
    next_run_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (firm_id, name)
);

CREATE TABLE IF NOT EXISTS copilot_scheduled_runs (
    id BIGSERIAL PRIMARY KEY,
    agent_id BIGINT NOT NULL REFERENCES copilot_scheduled_agents(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'running',
    result TEXT,
    session_id TEXT,
    started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ,
    duration_ms INTEGER
);

CREATE INDEX IF NOT EXISTS idx_scheduled_runs_agent ON copilot_scheduled_runs (agent_id);
CREATE INDEX IF NOT EXISTS idx_scheduled_runs_started ON copilot_scheduled_runs (started_at);


CREATE TABLE IF NOT EXISTS copilot_chat_sessions (
    session_id TEXT PRIMARY KEY,
    firm_id TEXT NOT NULL DEFAULT 'default',
    label TEXT NOT NULL,
    sdk_ids TEXT[] NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_chat_sessions_firm ON copilot_chat_sessions (firm_id, updated_at DESC);
