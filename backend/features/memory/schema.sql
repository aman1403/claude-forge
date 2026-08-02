-- Memory feature: long-term key-value memory with full-text search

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
