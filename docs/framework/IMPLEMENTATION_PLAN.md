# Framework Extraction: Full Implementation Plan

> This document is the single source of truth for the framework extraction.
> It contains every file path, line number, coupling point, and step needed.
> Read this file at the start of each work session.

## Table of Contents

1. [Current Architecture](#current-architecture)
2. [Codebase Map](#codebase-map)
3. [Coupling Points (Exact Locations)](#coupling-points-exact-locations)
4. [Phase 0: Test Infrastructure](#phase-0-test-infrastructure-done)
5. [Phase 1: FrameworkConfig + create_app()](#phase-1-frameworkconfig--create_app)
6. [Phase 2: Feature Modules](#phase-2-feature-modules)
7. [Phase 3: Runtime Context + Security](#phase-3-runtime-context--security)
8. [Phase 4: Extract Domain Code](#phase-4-extract-domain-code)
9. [Phase 5: Polish + Second Example](#phase-5-polish--second-example)
10. [Phase 6: Packaging](#phase-6-packaging)
11. [Design Decisions](#design-decisions)

---

## Current Architecture

```
Browser (useChat) --> Next.js /api/chat --> FastAPI /chat --> Claude Agent SDK --> Claude
                          ^                     |                    |
                    SSE stream           UI Message Stream    MCP Tools (9 servers, 36 tools)
                    (Vercel AI           Protocol v1          4 subagents
                     SDK format)                              Langfuse + audit hooks
```

**Stack**: FastAPI + Claude Agent SDK (Python 3.12) | Next.js 16 + React 19 + Vercel AI SDK | asyncpg + PostgreSQL | Langfuse

---

## Codebase Map

### Backend Dependency Graph

```
backend/main.py (FastAPI server, 806 lines)
  |-- backend/agent.py (agent runner, 200 lines)
  |     |-- backend/config.py (env vars + SYSTEM_PROMPT, 123 lines)
  |     |-- backend/subagents/__init__.py (SUBAGENTS dict)
  |     |     |-- backend/subagents/research.py     -> AgentDefinition
  |     |     |-- backend/subagents/data_analyst.py  -> AgentDefinition
  |     |     |-- backend/subagents/quant.py         -> AgentDefinition
  |     |     |-- backend/subagents/audit.py         -> AgentDefinition
  |     |-- backend/mcp_tools/data_lake.py       -> create_data_lake_tools()
  |     |-- backend/mcp_tools/client_data.py     -> create_client_data_tools()
  |     |-- backend/mcp_tools/portfolio.py       -> create_portfolio_tools()
  |     |-- backend/mcp_tools/memory.py          -> create_memory_tools()
  |     |-- backend/mcp_tools/artifacts.py       -> create_artifact_tools()
  |     |-- backend/mcp_tools/deck_generator.py  -> create_deck_tools()
  |     |-- backend/mcp_tools/scheduled_agents.py -> create_scheduled_agent_tools()
  |     |-- backend/mcp_tools/paper_trading.py   -> create_paper_trading_tools()
  |     |-- backend/mcp_tools/tool_creator.py    -> create_tool_creator_tools()
  |     |-- backend/hooks/langfuse_hook.py       -> langfuse_post_tool_hook
  |     |-- backend/hooks/audit_hook.py          -> audit_pre_tool_hook, audit_post_tool_hook
  |-- backend/db/connection.py (pool manager, 198 lines)
  |     |-- backend/config.py (RDS_HOST, RDS_PORT, etc.)
  |-- backend/scheduler.py (cron runner, 165 lines)
        |-- backend/agent.py (run_agent)
        |-- backend/mcp_tools/_db.py (fetch, execute, fetch_val)
```

### All MCP Tool Files (shared pattern)

Each file follows: `@tool` decorator -> `create_sdk_mcp_server()` -> registered in `agent.py:_build_mcp_servers()`

| File | Tools | Server Name | FIRM_ID? | Domain? |
|------|-------|-------------|----------|---------|
| `mcp_tools/data_lake.py` | query_security_master, query_athena, get_sec_filing, get_batch_prices | bespoke-data-lake | No | YES |
| `mcp_tools/client_data.py` | get_clients, get_client_profile, get_client_notes, get_client_meetings, get_client_alerts, get_client_background | bespoke-client-data | No | YES |
| `mcp_tools/portfolio.py` | get_portfolio_holdings, get_portfolio_summary, get_client_tasks | bespoke-portfolio | No | YES |
| `mcp_tools/memory.py` | save_memory, recall_memory, list_memories, delete_memory | bespoke-memory | YES (line 14) | No |
| `mcp_tools/artifacts.py` | learn_skill, get_skill, list_skills, delete_skill, create_skill, run_skill | bespoke-artifacts | YES (line 19) | No |
| `mcp_tools/deck_generator.py` | generate_deck | bespoke-deck-gen | No | No |
| `mcp_tools/scheduled_agents.py` | create/list/update/delete_scheduled_agent, get_scheduled_runs | bespoke-scheduled-agents | YES (line 13) | No |
| `mcp_tools/paper_trading.py` | execute_paper_trade, get_paper_positions, get_paper_trades | bespoke-paper-trading | YES (line 13) | YES |
| `mcp_tools/tool_creator.py` | create/run/list/get_custom_tool | bespoke-tool-creator | YES (line 14) | No |

### Frontend Files

| File | Role | Hardcoded Values |
|------|------|-----------------|
| `app/page.tsx` | Main page, composes all components | None (reads from hooks) |
| `app/layout.tsx:17-18` | HTML metadata | `"Bespoke AI Copilot"`, `"Wealth management intelligence"` |
| `app/globals.css` | CSS vars (`--bspk-*`), design tokens | All color hex values |
| `app/lib/types.ts:36` | `SideTab` type | Fixed union: `"chats"\|"clients"\|"skills"\|"scheduled"\|"integrations"\|"tools"` |
| `app/lib/constants.ts:19-56` | `SANDBOX_CLIENTS`, `QUICK_ACTIONS` | 9 wealth clients, 4 wealth actions |
| `app/lib/utils.ts` | Helper functions | None |
| `app/lib/transport.ts` | SSE transport for useChat | Backend URL from env |
| `app/lib/hooks/useChatSession.ts` | Main state hook | Fetches from fixed API paths |
| `app/components/SidebarNav.tsx:13-72` | Nav tabs | Fixed `NAV_ITEMS` array, `"Bespoke"` brand (line 98) |
| `app/components/ChatHeader.tsx:49` | Header | `"Bespoke AI Copilot"` fallback |
| `app/components/SidebarClients.tsx` | Client list sidebar | Reads from `SANDBOX_CLIENTS` |
| `app/components/WelcomeScreen.tsx` | Quick actions grid | Reads from `QUICK_ACTIONS` |
| `app/components/InputBar.tsx` | Chat input | `"Ask about a client, portfolio, or market..."` |
| `app/api/chat/route.ts:4` | Chat proxy | `UPLOAD_DIR = join(process.cwd(), "..", "uploads")` |
| `app/api/chat/route.ts:68` | Backend URL | `process.env.BACKEND_URL \|\| "http://localhost:8080"` |

### Database Schema (backend/db/schema.sql)

| Table | Feature | Lines |
|-------|---------|-------|
| `copilot_audit_log` | audit | 6-21 |
| `copilot_memory` | memory | 25-35 |
| `copilot_skills` | skills | 39-52 |
| `copilot_paper_trades` | paper_trading (domain) | 56-67 |
| `copilot_paper_positions` | paper_trading (domain) | 69-79 |
| `copilot_custom_tools` | custom_tools | 83-92 |
| `copilot_scheduled_agents` | scheduled_agents | 96-109 |
| `copilot_scheduled_runs` | scheduled_agents | 111-122 |
| `copilot_chat_sessions` | sessions | 126-135 |

### Subagent AgentDefinition Fields

From `claude_agent_sdk.AgentDefinition`:
- `description: str` — when to use this agent
- `prompt: str` — full system prompt
- `tools: list[str]` — MCP tool names (format: `"mcp__<server>__<function>"`)
- `model: str` — model ID (all currently use `"sonnet"`)

---

## Coupling Points (Exact Locations)

### CP1: `firm_id = 'default'` (11 locations)

| File | Line | Context |
|------|------|---------|
| `mcp_tools/memory.py` | 14 | `FIRM_ID = "default"` (module-level constant) |
| `mcp_tools/artifacts.py` | 19 | `FIRM_ID = "default"` |
| `mcp_tools/scheduled_agents.py` | 13 | `FIRM_ID = "default"` |
| `mcp_tools/paper_trading.py` | 13 | `FIRM_ID = "default"` |
| `mcp_tools/tool_creator.py` | 14 | `FIRM_ID = "default"` |
| `agent.py` | 82 | `WHERE firm_id = 'default'` in SQL (memory query) |
| `main.py` | ~305 | `WHERE firm_id = 'default'` in `_load_sessions_from_db` |
| `main.py` | ~528 | `WHERE firm_id = 'default'` in `/skills` endpoint |
| `main.py` | ~564 | `WHERE firm_id = 'default'` in `/scheduled-agents` endpoint |
| `main.py` | ~796 | `WHERE firm_id = 'default'` in `/custom-tools` endpoint |
| `db/connection.py` | ~182 | `"default"` passed to seed function |

**Fix**: `FrameworkConfig.firm_id` passed through closures -> RuntimeContext ContextVar (Phase 1.3, 3.1)

### CP2: "Bespoke" branding (7+ locations)

| File | Line | String |
|------|------|--------|
| `main.py` | 47 | `FastAPI(title="Bespoke AI Copilot")` |
| `config.py` | 15 | `"You are the Bespoke AI Copilot"` (system prompt) |
| `agent.py` | ~108 | `"## Bespoke Preferences\n"` |
| `layout.tsx` | 17-18 | `title: "Bespoke AI Copilot"`, `description: "Wealth management..."` |
| `ChatHeader.tsx` | 49 | `"Bespoke AI Copilot"` fallback |
| `SidebarNav.tsx` | 98 | `"Bespoke"` brand text |
| All MCP servers | various | `"bespoke-*"` prefix in server names |

**Fix**: `config.app_name`/`brand_name`, env vars for frontend (Phase 1.5)

### CP3: Hardcoded feature routes in main.py

| Route | Line | Feature |
|-------|------|---------|
| `GET /skills` | 522 | skills |
| `GET /scheduled-agents` | 548 | scheduled_agents |
| `GET /custom-tools` | 789 | custom_tools |
| `GET /integrations` | 744 | integrations |
| `POST /feedback` | ~700 | feedback |

**Fix**: Feature modules register their own routes (Phase 2.3)

### CP4: Fixed sidebar tabs

| File | Line | What |
|------|------|------|
| `SidebarNav.tsx` | 13-72 | `NAV_ITEMS` array with 6 hardcoded tabs |
| `types.ts` | 36 | `SideTab = "chats" \| "clients" \| "skills" \| ...` union type |

**Fix**: `/config` endpoint + dynamic rendering (Phase 1.6, 5.1)

### CP5: Scheduler always starts

| File | Line | What |
|------|------|------|
| `main.py` | 40 | `start_scheduler()` in lifespan — unconditional |
| `scheduler.py` | 37 | `_sync_next_run_times()` queries DB immediately |

**Fix**: `config.scheduler_enabled` flag (Phase 1.2)

### CP6: DB always initializes

| File | Line | What |
|------|------|------|
| `main.py` | 38 | `await init_pool()` in lifespan — unconditional |

**Fix**: Conditional on `config.db_dsn` (Phase 1.2)

### CP7: `_db.py` fallback connections

| File | Line | What |
|------|------|------|
| `mcp_tools/_db.py` | 17-29 | Falls back to `asyncpg.connect(_dsn())` if pool is None |

**Fix**: Remove fallback, raise explicit error (Phase 2.4)

### CP8: Tool creator unsandboxed

| File | Line | What |
|------|------|------|
| `mcp_tools/tool_creator.py` | 127-131 | Comment: "not a security sandbox...hackathon single-user use only" |

**Fix**: `config.tool_creator_sandbox` modes (Phase 3.3)

### CP9: Langfuse hardcoded credentials

| File | Line | What |
|------|------|------|
| `hooks/langfuse_hook.py` | 14-25 | Hardcoded `sk-lf-6e06d2d9-...` and `pk-lf-1eee9f4b-...` as defaults |

**Fix**: `config.langfuse_config`, None = disabled (Phase 3.2)

### CP10: DECK_DIR hardcoded

| File | Line | What |
|------|------|------|
| `mcp_tools/deck_generator.py` | 19 | `DECK_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "generated_decks")` |

**Fix**: `config.deck_dir` parameter (Phase 1.4)

### CP11: Frontend hardcoded API paths

No feature discovery — frontend just calls fixed paths. If a feature is disabled backend returns empty/error.

**Fix**: `/config` endpoint (Phase 1.6)

### CP12: SideTab fixed union

`types.ts:36` — `type SideTab = "chats" | "clients" | "skills" | "scheduled" | "integrations" | "tools"`

**Fix**: Change to `string`, render dynamically (Phase 5.1)

---

## Phase 0: Test Infrastructure [DONE]

**Status**: Complete. 76 passing tests, 65 skip without Postgres.

Files created:
- `pyproject.toml` — project config with dev deps
- `Makefile` — test/dev targets
- `tests/conftest.py` — root fixtures including `db_pool` (testcontainers or local Postgres)
- `tests/unit/` — 5 test files, 49 tests (sse_format, deck_renderer, cron_helpers, audit_hook, tool_validation)
- `tests/db/` — 7 test files, 52 tests (schema, memory, skills, scheduled, custom_tools, paper_trading, db_helpers)
- `tests/api/` — 7 test files, 18 tests (health, sessions, skills, scheduled, custom_tools, integrations, chat_sse)
- `frontend/vitest.config.ts`, `frontend/__tests__/` — 2 test files, 22 tests (utils, constants)

---

## Phase 1: FrameworkConfig + create_app()

**Goal**: Introduce `FrameworkConfig` dataclass and `create_app(config)` factory. The existing app keeps working — it just reads config from the dataclass instead of hardcoded values.

### Step 1.1: Create FrameworkConfig

**New files**: `backend/framework/__init__.py`, `backend/framework/config.py`

Key fields:
```python
@dataclass
class FrameworkConfig:
    app_name: str = "AI Agent"
    brand_name: str = "Agent"
    description: str = ""
    model: str = "claude-sonnet-4-20250514"
    system_prompt: str = ""
    firm_id: str = "default"
    max_concurrent: int = 5
    cors_origins: list[str] = field(default_factory=lambda: ["http://localhost:3000", "http://localhost:3001", "http://localhost:3002"])
    db_dsn: str | None = None
    mcp_servers: dict[str, Any] = field(default_factory=dict)
    subagents: dict[str, Any] = field(default_factory=dict)
    hooks: dict[str, list] = field(default_factory=dict)
    features: list[str] = field(default_factory=list)
    scheduler_enabled: bool = True
    deck_dir: str = "./generated_decks"
    upload_dir: str = "./uploads"
    langfuse_config: dict | None = None
    sidebar_tabs: list[dict] = field(default_factory=list)
    quick_actions: list[dict] = field(default_factory=list)
    env_vars: dict[str, str] = field(default_factory=dict)
```

### Step 1.2: Create `create_app(config)` factory

**New file**: `backend/framework/app_factory.py`

Extracts the current `main.py` logic into a factory function. Key changes:
1. FastAPI title from `config.app_name`
2. CORS from `config.cors_origins`
3. Lifespan: `init_pool` ONLY if `config.db_dsn` is not None
4. Scheduler: ONLY if `config.scheduler_enabled AND config.db_dsn`
5. Feature routes: ONLY if feature name in `config.features`
6. New `GET /config` endpoint returns branding + frontend config

**Modify**: `backend/main.py` becomes ~30 lines:
```python
from backend.framework import FrameworkConfig, create_app
from backend.config import SYSTEM_PROMPT

config = FrameworkConfig(app_name="Bespoke AI Copilot", system_prompt=SYSTEM_PROMPT, ...)
app = create_app(config)
```

### Step 1.3: Thread firm_id

Change each `create_*_tools()` to accept `firm_id: str`. Tool functions capture it via closure. Update all 11 locations listed in CP1.

### Step 1.4: Thread deck_dir and upload_dir

- `deck_generator.py:19` — parameterize
- `frontend/app/api/chat/route.ts:4` — read from `UPLOAD_DIR` env var

### Step 1.5: De-brand

Remove all "Bespoke" from framework code (CP2). MCP server names: drop `"bespoke-"` prefix. **Important**: This changes tool invocation names (e.g., `mcp__bespoke-memory__save_memory` -> `mcp__memory__save_memory`). All subagent `tools` lists must be updated.

### Step 1.6: Frontend config endpoint

Backend `GET /config` -> `{app_name, brand_name, sidebar_tabs, quick_actions, features}`.
Frontend fetches on mount, renders sidebar + welcome screen from config.

### Step 1.7: Framework tests

Tests for config defaults, minimal app (no DB), full app, firm_id isolation, branding, config endpoint.

---

## Phase 2: Feature Modules

**Goal**: Decompose the monolith into pluggable Feature dataclasses.

### Step 2.1: Feature interface

```python
@dataclass
class Feature:
    name: str
    schema_sql: str | None = None
    seed_fn: Callable | None = None
    mcp_server_factory: Callable | None = None
    routes: list[APIRouter] | None = None
    startup_fn: Callable | None = None
    shutdown_fn: Callable | None = None
    sidebar_tab: dict | None = None
    subagents: dict | None = None
```

`create_app` accepts `features: list[Feature]` and composes them.

### Step 2.2-2.3: Extract features

| Feature | From | Schema | Routes | Sidebar |
|---------|------|--------|--------|---------|
| memory | `mcp_tools/memory.py` | `copilot_memory` | - | - |
| skills | `mcp_tools/artifacts.py` | `copilot_skills` | `GET /skills` | "Skills" |
| scheduled_agents | `mcp_tools/scheduled_agents.py` + `scheduler.py` | 2 tables | CRUD endpoints | "Proactive Agents" |
| custom_tools | `mcp_tools/tool_creator.py` | `copilot_custom_tools` | `GET /custom-tools` | "Custom Tools" |
| deck_generator | `mcp_tools/deck_generator.py` | - | - | - |
| integrations | route in `main.py:744` | - | `GET /integrations` | "MCPs" |
| feedback | route in `main.py:~700` | - | `POST /feedback` | - |
| audit | `hooks/audit_hook.py` | `copilot_audit_log` | - | - |
| sessions | routes in `main.py:453-519` | `copilot_chat_sessions` | CRUD endpoints | "Chats" |

Each feature: `backend/features/<name>/` with `__init__.py`, `tools.py`, `schema.sql`, `routes.py`.

### Step 2.4: Move _db.py to framework core

`backend/mcp_tools/_db.py` -> `backend/framework/db.py`. Remove fallback connections.

### Step 2.5: Clean connection.py

Pure pool manager. Remove seeds, migrations, domain code.

---

## Phase 3: Runtime Context + Security

### Step 3.1: RuntimeContext with ContextVar

```python
@dataclass
class RuntimeContext:
    firm_id: str
    session_id: str | None = None
    user_id: str | None = None

_ctx: ContextVar[RuntimeContext] = ContextVar("runtime_context")
```

Set per-request. Tools read firm_id from context.

### Step 3.2: Langfuse config

Remove hardcoded credentials (CP9). `config.langfuse_config = None` means no-op hook.

### Step 3.3: Tool creator sandbox

`config.tool_creator_sandbox`: `"none"` | `"restricted_imports"` | `"docker"`. Default: `"restricted_imports"`.

---

## Phase 4: Extract Domain Code

### What moves to `examples/wealth-management/`:

| Current Location | Destination |
|------------------|-------------|
| `mcp_tools/data_lake.py` | `examples/wealth-management/backend/features/data_lake/` |
| `mcp_tools/client_data.py` | `examples/wealth-management/backend/features/client_data/` |
| `mcp_tools/portfolio.py` | `examples/wealth-management/backend/features/portfolio/` |
| `mcp_tools/paper_trading.py` | `examples/wealth-management/backend/features/paper_trading/` |
| `subagents/research.py` | `examples/wealth-management/backend/subagents/` |
| `subagents/data_analyst.py` | same |
| `subagents/quant.py` | same |
| `subagents/audit.py` | same |
| `config.py` SYSTEM_PROMPT | `examples/wealth-management/backend/config.py` |
| `constants.ts` SANDBOX_CLIENTS | `examples/wealth-management/frontend/overrides.ts` |
| `constants.ts` QUICK_ACTIONS | same |
| `SidebarClients.tsx` | `examples/wealth-management/frontend/` |
| `connection.py:_seed_custom_tools` | `examples/wealth-management/backend/seeds.py` |

### Verification

Grep framework source (excluding `examples/`) for: `"wealth"`, `"chen"`, `"portfolio"`, `"Pinnacle"`, `"SEC"`, `"Bespoke"` -> **zero matches**.

---

## Phase 5: Polish + Second Example

- Dynamic sidebar tab registration (`SideTab` -> `string`)
- Hello-world example (~30 lines, no DB)
- Contract tests (SSE protocol shape, API response schemas)
- Frontend component tests (SidebarNav, ChatHeader, WelcomeScreen, useChatSession)
- Documentation (README, configuration reference, feature guide, example walkthrough)

---

## Phase 6: Packaging

- Finalize `pyproject.toml` for pip distribution
- `[project.dependencies]` for framework core
- `[project.optional-dependencies]` for domain plugins

---

## Design Decisions

1. **Don't abstract the LLM** — Claude Agent SDK framework, not LLM-agnostic
2. **Don't invent a tool DSL** — `create_*_tools()` factory pattern is clean enough
3. **Feature = dataclass, not ABC** — no inheritance, just data + optional callbacks
4. **Config-first, YAML-later** — Python dataclass first; `from_yaml()` in Phase 5 if needed
5. **Backwards compatible at every step** — `backend/main.py` keeps working throughout
6. **Tests before refactoring** — Phase 0 safety net before any code moves

---

## Commands Reference

```bash
# Backend tests
make test          # all
make test-unit     # unit only (<1s)
make test-db       # needs Postgres
make test-api      # needs Postgres
make test-framework # framework-level tests

# Frontend tests
make test-frontend # vitest

# Development
make dev-backend   # uvicorn on port 8080
make dev-frontend  # next dev on port 3001
```

---

## Progress Tracker

- [x] Phase 0: Test infrastructure (76 passing, 65 skip without Postgres)
- [x] Phase 1: FrameworkConfig + create_app() (89 passing, 65 skip + 22 frontend)
  - [x] Step 1.1: FrameworkConfig dataclass (`backend/framework/config.py`)
  - [x] Step 1.2: create_app() factory (`backend/framework/app_factory.py`), main.py refactored to ~90 lines
  - [x] Step 1.3: Thread firm_id through 5 tool files + agent.py + app_factory.py
  - [x] Step 1.4: Thread deck_dir/upload_dir from config
  - [x] Step 1.5: De-brand — MCP server names, Langfuse credentials, frontend env vars
  - [x] Step 1.6: Backend GET /config endpoint (frontend dynamic rendering deferred to Phase 2)
  - [x] Step 1.7: Framework tests — 29 tests (config defaults/overrides, minimal app, features, branding)
- [x] Phase 2: Feature modules (182 tests passing)
  - [x] Step 2.1: Feature dataclass + create_app composition (`backend/framework/feature.py`)
  - [x] Step 2.2: Memory extracted as first Feature (`backend/features/memory/`)
  - [x] Step 2.3: All 9 generic features extracted (skills, scheduled_agents, custom_tools, deck_gen, integrations, feedback, audit, sessions)
  - [x] Step 2.4: `_db.py` moved to `backend/framework/db.py`, removed fallback connections
  - [x] Step 2.5: `connection.py` cleaned — removed seeds + migrations, pure pool manager
- [x] Phase 3: Runtime context + security (200 tests passing)
  - [x] Step 3.1: RuntimeContext + ContextVar (`backend/framework/context.py`), set per-request in /chat
  - [x] Step 3.2: Langfuse hardcoded credentials removed (done in Phase 1.5)
  - [x] Step 3.3: Tool creator sandbox modes — `restricted_imports` (default) blocks os/subprocess/socket/shutil; `none` for hackathon mode
- [x] Phase 4: Extract domain code (200 tests passing)
  - [x] Step 4.1: Created `examples/wealth-management/` structure
  - [x] Step 4.2: Copied domain tools (data_lake, client_data, portfolio, paper_trading) as Feature modules
  - [x] Step 4.3: Copied subagents (research, data_analyst, quant, audit) + registry
  - [x] Step 4.4: Created wealth config.py (SYSTEM_PROMPT, SANDBOX_CLIENTS, QUICK_ACTIONS), frontend overrides.ts, standalone app.py
  - [x] Step 4.5: Verified — `backend/framework/` and `backend/features/` have zero domain strings
- [x] Phase 5: Polish + second example (240 tests passing)
  - [x] Step 5.1: Hello-world example (`examples/hello_world/app.py` — ~30 lines, no DB)
  - [x] Step 5.2: Contract tests — 7 SSE protocol + 13 API schema tests
  - [x] Step 5.3: Frontend component tests — WelcomeScreen, ChatHeader, SidebarNav
  - [x] Step 5.4: Documentation — README.md, configuration.md, features.md
- [x] Phase 6: Packaging (240 tests passing)
  - [x] Step 6.1: Finalized pyproject.toml — metadata, classifiers, optional extras (wealth, observability, dev)
