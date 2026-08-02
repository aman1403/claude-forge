-- Sessions feature: chat session persistence

CREATE TABLE IF NOT EXISTS copilot_chat_sessions (
    session_id TEXT PRIMARY KEY,
    firm_id TEXT NOT NULL DEFAULT 'default',
    label TEXT NOT NULL,
    sdk_ids TEXT[] NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_chat_sessions_firm ON copilot_chat_sessions (firm_id, updated_at DESC);
