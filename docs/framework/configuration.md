# Configuration Reference

All configuration is via the `FrameworkConfig` dataclass in `backend/framework/config.py`.

## Fields

### Identity & Branding

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `app_name` | `str` | `"AI Agent"` | Display name (FastAPI title, header, /config) |
| `brand_name` | `str` | `"Agent"` | Short brand for sidebar |
| `description` | `str` | `""` | App description for metadata |

### Agent

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `model` | `str` | `"claude-sonnet-4-20250514"` | Claude model ID |
| `system_prompt` | `str` | `""` | System prompt (domain-specific) |
| `max_concurrent` | `int` | `5` | Max concurrent agent subprocesses |
| `permission_mode` | `str` | `"bypassPermissions"` | SDK permission mode |

### Multi-tenancy

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `firm_id` | `str` | `"default"` | Tenant isolation key for all DB queries |

### Database

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `db_dsn` | `str \| None` | `None` | PostgreSQL DSN. None = no DB |

### Features

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `features` | `list[str]` | `[sessions, skills, ...]` | Enabled feature names |
| `scheduler_enabled` | `bool` | `True` | Start background scheduler |

### Security

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `tool_creator_sandbox` | `str` | `"restricted_imports"` | `"none"`, `"restricted_imports"`, `"docker"` |

### Paths

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `deck_dir` | `str` | `"./generated_decks"` | Deck output directory |
| `upload_dir` | `str` | `"./uploads"` | File upload directory |

### Observability

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `langfuse_config` | `dict \| None` | `None` | Langfuse config. None = disabled |

### Frontend

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `sidebar_tabs` | `list[dict]` | `[]` | Sidebar tabs: `{key, label, icon}` |
| `quick_actions` | `list[dict]` | `[]` | Welcome screen cards: `{title, description, prompt, icon}` |
| `cors_origins` | `list[str]` | `[localhost:3000-3002]` | CORS allowed origins |

### Environment

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `env_vars` | `dict[str, str]` | `{}` | Extra env vars for Claude CLI subprocess |
