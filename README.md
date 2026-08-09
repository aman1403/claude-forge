# Claude Forge

Build AI agent applications with the [Claude Agent SDK](https://pypi.org/project/claude-agent-sdk/). Get a production-ready backend + frontend in minutes — memory, skills, scheduled agents, deck generation, and more out of the box.

**🚀 Live demo:** [claude-forge-aman1403s-projects.vercel.app](https://claude-forge-aman1403s-projects.vercel.app) — Next.js frontend on Vercel, FastAPI backend on Render (demo-hardened: tool allow-list + per-IP rate limiting).

## What You Get

- **FastAPI backend** with SSE streaming (Vercel AI SDK compatible)
- **Next.js chat frontend** — dark theme, sidebar, tool traces, deck rendering
- **9 built-in features**: memory, skills, scheduled agents, custom tools, deck generation, integrations, feedback, audit, sessions
- **Plugin system**: add your own tools, routes, and sidebar tabs as `Feature` dataclasses
- **Config-driven**: branding, sidebar tabs, quick actions, features — all from one `FrameworkConfig`
- **Multi-tenant**: `firm_id` isolation across all database queries
- **229 tests** across unit, DB, API, framework, contract, and frontend layers

## Quick Start

### 1. Install

```bash
git clone https://github.com/aman1403/claude-forge.git
cd claude-forge

# Backend
python3.12 -m venv backend/.venv
source backend/.venv/bin/activate
pip install -e ".[dev]"

# Frontend
cd frontend && npm install && cd ..
```

### 2. Set your API key

```bash
cp .env.example .env
# Edit .env — set ANTHROPIC_API_KEY
```

### 3. Run

```bash
# Terminal 1 — Backend
source backend/.venv/bin/activate
uvicorn backend.main:app --reload --port 8080

# Terminal 2 — Frontend
cd frontend && npm run dev -- -p 3001
```

Open **http://localhost:3001**

## Build Your Own Agent

```python
from claude_agent_sdk import tool, create_sdk_mcp_server
from backend.framework import FrameworkConfig, Feature, create_app

# 1. Define a tool
@tool("lookup", "Look up a customer by name.", {"name": str})
async def lookup(args):
    return {"content": [{"type": "text", "text": f"Found: {args['name']}"}]}

# 2. Wrap it in a Feature
crm_feature = Feature(
    name="crm",
    mcp_server_factory=lambda **kw: create_sdk_mcp_server("crm", tools=[lookup]),
    mcp_server_name="crm",
    sidebar_tab={"key": "crm", "label": "CRM", "icon": "users"},
)

# 3. Configure and create
config = FrameworkConfig(
    app_name="Support Bot",
    system_prompt="You are a support assistant. Use the lookup tool to find customers.",
    db_dsn=None,              # no database needed
    scheduler_enabled=False,
    features=[],
    quick_actions=[
        {"title": "Find Customer", "prompt": "Look up John", "description": "Search CRM", "icon": "search"}
    ],
)

app = create_app(config, features=[crm_feature])
# Run: uvicorn myapp:app --port 8080
```

That's it. The framework handles SSE streaming, session management, the chat UI, and everything else.

## Architecture

```
Browser (useChat) --> Next.js /api/chat --> FastAPI /chat --> Claude Agent SDK --> Claude
                          |                     |                    |
                    SSE stream           create_app(config)    Feature modules
                                         + Feature list        (MCP tools, routes,
                                                                schema, sidebar tabs)
```

## Project Structure

```
claude-forge/
├── backend/
│   ├── framework/                # Core engine
│   │   ├── config.py             #   FrameworkConfig — 25+ configurable fields
│   │   ├── app_factory.py        #   create_app(config, features) -> FastAPI
│   │   ├── feature.py            #   Feature dataclass — the plugin interface
│   │   ├── context.py            #   RuntimeContext — per-request state (firm_id, session_id)
│   │   └── db.py                 #   Database helpers: fetch, execute, fetch_val
│   │
│   ├── features/                 # Built-in features (all optional)
│   │   ├── memory/               #   Key-value memory across sessions
│   │   ├── skills/               #   Learn document styles, reusable workflows
│   │   ├── scheduled_agents/     #   Cron-based recurring agent runs
│   │   ├── custom_tools/         #   Agent-created Python functions
│   │   ├── deck_generator/       #   HTML slide deck generation
│   │   ├── integrations/         #   External MCP connections
│   │   ├── feedback/             #   User feedback recording
│   │   ├── audit/                #   Tool call audit trail
│   │   └── sessions/             #   Chat session persistence
│   │
│   ├── agent.py                  # Agent runner (reads tools from features)
│   ├── main.py                   # Default app entry point
│   └── ...
│
├── frontend/                     # Next.js chat UI (config-driven)
├── examples/hello_world/         # Minimal example (~30 lines)
├── tests/                        # 229 tests across 6 layers
└── docs/framework/               # Configuration reference, feature guide
```

## Built-in Features

| Feature | What it does | Needs DB? |
|---------|-------------|-----------|
| **Memory** | Persist facts, preferences, feedback across sessions | Yes |
| **Skills** | Learn document styles, create reusable workflows with parameters | Yes |
| **Scheduled Agents** | Run prompts on cron schedules (daily briefs, weekly reports) | Yes |
| **Custom Tools** | Agent creates and executes Python functions at runtime | Yes |
| **Deck Generator** | Generate HTML slide decks from structured data | No |
| **Integrations** | List external MCP connections (Gmail, Slack, etc.) | No |
| **Feedback** | Record user thumbs up/down to Langfuse | No |
| **Audit** | Log every tool call with timing to PostgreSQL | Yes |
| **Sessions** | Persist chat sessions across page reloads | Yes |

## Configuration

Everything is driven by `FrameworkConfig`:

```python
FrameworkConfig(
    app_name="My Agent",              # Header, metadata, /config endpoint
    brand_name="Acme",                # Sidebar brand
    system_prompt="You are...",       # Agent instructions
    firm_id="acme-corp",              # Multi-tenant data isolation
    db_dsn="postgresql://...",        # None = no database
    scheduler_enabled=False,          # Skip background scheduler
    tool_creator_sandbox="restricted_imports",  # Security: none | restricted_imports | docker
    features=["skills", "memory"],    # Which feature routes to enable
    sidebar_tabs=[...],               # Frontend sidebar configuration
    quick_actions=[...],              # Welcome screen cards
)
```

Full reference: [docs/framework/configuration.md](docs/framework/configuration.md)

## Feature Plugin System

Create a `Feature` to add tools, routes, schema, and sidebar tabs:

```python
from backend.framework.feature import Feature

my_feature = Feature(
    name="my_feature",
    schema_sql="CREATE TABLE IF NOT EXISTS ...",       # Applied on startup
    mcp_server_factory=create_my_tools,                # MCP tool registration
    router=my_fastapi_router,                          # API routes
    sidebar_tab={"key": "mine", "label": "My Tab", "icon": "star"},
    startup_fn=my_startup_hook,                        # Lifespan startup
)
```

Guide: [docs/framework/features.md](docs/framework/features.md)

## Deployment

The repo ships with everything needed for a free-tier deployment:

- **Backend** — `Dockerfile` (Python 3.12 + Node.js for the Claude Code CLI) and a
  `render.yaml` blueprint for [Render](https://render.com). Set `ANTHROPIC_API_KEY`
  in the dashboard; optionally point `RDS_*` at a free
  [Neon](https://neon.tech) Postgres to enable sessions, skills, scheduled agents,
  memory, and audit.
- **Frontend** — deploy `frontend/` to [Vercel](https://vercel.com) with
  `BACKEND_URL` pointing at the backend.

Hardening for public demos (all env-driven, see `backend/main.py`):

| Env var | Effect |
|---------|--------|
| `FORGE_DEMO_MODE=1` | Disables shell/file tools and the custom-tool executor; rate-limits `/chat` per IP |
| `FORGE_CHAT_RATE_LIMIT=20` | Requests per IP per hour in demo mode (default 20) |
| `FORGE_MAX_CONCURRENT=2` | Caps concurrent agent subprocesses (default 5) |
| `FORGE_FEATURES=integrations,feedback` | Trims enabled features (e.g. on a DB-less host) |

## Testing

```bash
make test            # All backend tests
make test-unit       # Pure functions only (<1s)
make test-db         # Needs Docker for testcontainers
make test-api        # API endpoint tests
make test-framework  # Framework-level tests
make test-contract   # SSE protocol + API schema validation
make test-frontend   # Vitest component tests
```

## Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI + [Claude Agent SDK](https://pypi.org/project/claude-agent-sdk/) (Python 3.12) |
| Frontend | Next.js 16 + React 19 + [Vercel AI SDK](https://ai-sdk.dev/) |
| Database | PostgreSQL via asyncpg (optional) |
| Streaming | SSE — Vercel AI SDK UI Message Stream Protocol v1 |
| Testing | pytest (194 backend) + vitest (35 frontend) |

## License

MIT
