-- Skills feature: artifact learning and reusable workflow templates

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
