-- Scheduled agents feature: cron-based recurring agent runs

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
