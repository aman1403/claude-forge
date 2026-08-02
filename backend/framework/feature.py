"""Feature — a pluggable capability module for the agent framework.

Each Feature owns its own schema, MCP tools, API routes, lifecycle hooks,
and sidebar tab. Features are composed by create_app() at startup.

Example:
    memory_feature = Feature(
        name="memory",
        schema_sql=Path("schema.sql").read_text(),
        mcp_server_factory=lambda firm_id: create_memory_tools(firm_id),
        sidebar_tab={"key": "memory", "label": "Memory", "icon": "brain"},
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Awaitable

from fastapi import APIRouter


@dataclass
class Feature:
    """A self-contained framework capability.

    Features are registered with create_app() and composed at startup.
    Each feature can contribute MCP tools, API routes, database schema,
    seed data, lifecycle hooks, and sidebar configuration.
    """

    name: str
    """Unique feature identifier (e.g., 'memory', 'skills', 'scheduled_agents')."""

    # --- Database ---
    schema_sql: str | None = None
    """SQL DDL to apply on startup. CREATE IF NOT EXISTS for idempotency."""

    seed_fn: Callable[..., Awaitable[None]] | None = None
    """Async function called after schema application. Signature: async (conn) -> None."""

    # --- MCP Tools ---
    mcp_server_factory: Callable[..., Any] | None = None
    """Factory function that returns an MCP server config.
    Called with (firm_id: str) and optional kwargs."""

    mcp_server_name: str | None = None
    """Override the MCP server name (dict key in _build_mcp_servers).
    Defaults to feature name if not set."""

    # --- API Routes ---
    router: APIRouter | None = None
    """FastAPI router with this feature's HTTP endpoints."""

    # --- Lifecycle ---
    startup_fn: Callable[..., Awaitable[None]] | None = None
    """Async function called during app lifespan startup."""

    shutdown_fn: Callable[..., Awaitable[None]] | None = None
    """Async function called during app lifespan shutdown."""

    # --- Frontend ---
    sidebar_tab: dict[str, str] | None = None
    """Sidebar tab definition: {key, label, icon}. None = no sidebar tab."""

    # --- Subagents ---
    subagents: dict[str, Any] = field(default_factory=dict)
    """Subagent definitions this feature contributes."""
