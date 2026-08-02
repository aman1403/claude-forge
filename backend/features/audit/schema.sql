-- Audit feature: tool call audit trail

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
