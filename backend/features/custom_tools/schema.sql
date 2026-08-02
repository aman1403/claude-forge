-- Custom tools feature: agent-created reusable Python functions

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
