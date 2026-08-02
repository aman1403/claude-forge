# Agent Framework

A reusable framework for building AI agent applications with the Claude Agent SDK.

Built from the Bespoke AI Copilot — battle-tested in production for wealth management. Now extracted as a generic framework anyone can use to build their own domain-specific AI agent app.

## What You Get

- **FastAPI backend** with SSE streaming (Vercel AI SDK compatible)
- **Next.js frontend** with chat UI, sidebar, welcome screen
- **9 built-in features**: memory, skills, scheduled agents, custom tools, deck generation, integrations, feedback, audit, sessions
- **Feature module system**: add your own tools, routes, and sidebar tabs as Feature dataclasses
- **Config-driven**: branding, sidebar tabs, quick actions, features — all from `FrameworkConfig`
- **Multi-tenant ready**: `firm_id` isolation throughout
- **240+ tests** across unit, DB, API, framework, contract, and frontend layers

## Quick Start

### Minimal App (no database)

```python
from claude_agent_sdk import tool, create_sdk_mcp_server
from backend.framework import FrameworkConfig, Feature, create_app

@tool("greet", "Greet someone.", {"name": str})
async def greet(args):
    return {"content": [{"type": "text", "text": f"Hello, {args['name']}!"}]}

config = FrameworkConfig(
    app_name="My Agent",
    system_prompt="You are a helpful assistant.",
    db_dsn=None,
    scheduler_enabled=False,
    features=[],
)

greet_feature = Feature(
    name="greet",
    mcp_server_factory=lambda **kw: create_sdk_mcp_server("greet", tools=[greet]),
    mcp_server_name="greet",
)

app = create_app(config, features=[greet_feature])
```

Run: `uvicorn myapp:app --port 8080`

### Full App (with database and all features)

See `examples/wealth_management/` for a complete wealth management copilot with data lake integration, subagents, and domain-specific tools.

## Architecture

```
Browser (useChat) --> Next.js /api/chat --> FastAPI /chat --> Claude Agent SDK --> Claude
                          ^                     |                    |
                    SSE stream           create_app(config)    Feature modules
                    (Vercel AI           + Feature composition  (tools, routes,
                     SDK format)                                 schema, sidebar)
```

## Key Concepts

### FrameworkConfig

Single dataclass that drives the entire app. See [Configuration Reference](configuration.md).

### Feature

A pluggable capability module. Each Feature can contribute:
- MCP tools (via `mcp_server_factory`)
- API routes (via `router`)
- Database schema (via `schema_sql`)
- Seed data (via `seed_fn`)
- Lifecycle hooks (via `startup_fn`, `shutdown_fn`)
- Sidebar tabs (via `sidebar_tab`)

See [Feature Guide](features.md).

## Commands

```bash
make test          # all backend tests
make test-unit     # unit only (<1s)
make test-db       # needs Docker/Postgres
make test-api      # needs Docker/Postgres
make test-framework # framework tests
make test-contract  # API contract tests
make test-frontend  # vitest
```
