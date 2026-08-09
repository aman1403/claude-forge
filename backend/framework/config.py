"""FrameworkConfig — the single source of truth for an agent app's configuration.

Every value that was previously hardcoded across the codebase is now a field
on this dataclass. The create_app() factory reads it to construct the FastAPI
app, register MCP tools, configure the scheduler, etc.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Awaitable


@dataclass
class FrameworkConfig:
    """Configuration for an agent framework application.

    Passed to create_app() to construct a fully configured FastAPI app.
    All fields have sensible defaults so a minimal app requires very few overrides.
    """

    # --- Identity & branding ---
    app_name: str = "AI Agent"
    """Display name used in FastAPI title, frontend header, /config endpoint."""

    brand_name: str = "Agent"
    """Short brand shown in the sidebar. E.g. 'Forge', 'Acme'."""

    description: str = ""
    """App description for metadata."""

    # --- Agent ---
    model: str = "claude-sonnet-4-20250514"
    """Claude model ID for the main agent."""

    system_prompt: str = ""
    """System prompt for the main agent. Domain-specific — set by the app, not the framework."""

    max_concurrent: int = 5
    """Maximum concurrent agent subprocesses (global semaphore cap)."""

    permission_mode: str = "bypassPermissions"
    """Claude Agent SDK permission mode."""

    allowed_tools: list[str] = field(default_factory=list)
    """Tools the agent may use. Empty = SDK default tool set."""

    disallowed_tools: list[str] = field(default_factory=list)
    """Tools the agent may never use (e.g. ["Bash", "Write"] for a public demo)."""

    # --- Multi-tenancy ---
    firm_id: str = "default"
    """Tenant isolation key. All DB queries filter by this value."""

    # --- Networking ---
    cors_origins: list[str] = field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://localhost:3001",
            "http://localhost:3002",
        ]
    )
    """CORS allowed origins for the FastAPI app."""

    # --- Database ---
    db_dsn: str | None = None
    """PostgreSQL DSN. None = no database, all DB-backed features disabled."""

    # --- MCP Tools ---
    mcp_servers: dict[str, Any] = field(default_factory=dict)
    """MCP tool servers to register. Keys are server names, values are
    create_sdk_mcp_server() results or stdio dicts."""

    # --- Subagents ---
    subagents: dict[str, Any] = field(default_factory=dict)
    """Subagent definitions. Keys are names, values are AgentDefinition instances."""

    # --- Hooks ---
    pre_tool_hooks: list[Any] = field(default_factory=list)
    """PreToolUse hook functions. Signature: async (input_data, tool_use_id, context) -> dict."""

    post_tool_hooks: list[Any] = field(default_factory=list)
    """PostToolUse hook functions."""

    # --- Features ---
    features: list[str] = field(default_factory=lambda: [
        "sessions", "skills", "scheduled_agents", "custom_tools",
        "integrations", "feedback",
    ])
    """Enabled feature names. Controls which routes/tools/sidebar tabs are active."""

    # --- Scheduler ---
    scheduler_enabled: bool = True
    """Whether to start the background scheduler on startup. Requires db_dsn."""

    # --- File paths ---
    deck_dir: str = "./generated_decks"
    """Directory for generated deck HTML files."""

    upload_dir: str = "./uploads"
    """Directory for uploaded files."""

    # --- Security ---
    tool_creator_sandbox: str = "restricted_imports"
    """Sandbox mode for the custom tool creator.
    'none' = no sandbox (hackathon mode, any import allowed),
    'restricted_imports' = only allow safe imports (numpy, pandas, math, json, datetime),
    'docker' = run in isolated container (placeholder, not yet implemented)."""

    # --- Observability ---
    langfuse_config: dict[str, str] | None = None
    """Langfuse configuration. None = disabled (no observability hook).
    Expected keys: secret_key, public_key, host."""

    # --- Frontend config (served via GET /config) ---
    sidebar_tabs: list[dict[str, str]] = field(default_factory=list)
    """Sidebar tabs for the frontend. Each dict: {key, label, icon}.
    Features can also contribute tabs via the Feature.sidebar_tab field."""

    quick_actions: list[dict[str, str]] = field(default_factory=list)
    """Welcome screen quick actions. Each dict: {title, description, prompt, icon}."""

    # --- Environment ---
    env_vars: dict[str, str] = field(default_factory=dict)
    """Extra environment variables forwarded to the Claude CLI subprocess.
    AWS credentials, API keys, etc."""

    # --- Extensibility ---
    db_schema_paths: list[str] = field(default_factory=list)
    """Additional SQL schema files to apply on startup (after feature schemas)."""

    db_seed_fns: list[Callable[..., Awaitable[None]]] = field(default_factory=list)
    """Async seed functions called after schema application. Signature: async (conn) -> None."""
