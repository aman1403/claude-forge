"""RuntimeContext — per-request context flowing through the async call stack.

Uses Python's ContextVar to provide request-scoped state (firm_id, session_id,
etc.) to MCP tool functions without passing parameters through every layer.

Usage in tool functions:
    from backend.framework.context import get_firm_id
    firm_id = get_firm_id()  # returns current request's firm_id or "default"

Set by the /chat endpoint at the start of each request:
    from backend.framework.context import set_context, RuntimeContext
    set_context(RuntimeContext(firm_id=config.firm_id, session_id=sid))
"""

from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass, field
from uuid import uuid4


@dataclass
class RuntimeContext:
    """Per-request context data."""

    firm_id: str = "default"
    """Tenant isolation key."""

    session_id: str | None = None
    """Current chat session ID."""

    user_id: str | None = None
    """Authenticated user ID (future use)."""

    request_id: str = field(default_factory=lambda: str(uuid4()))
    """Unique request identifier for tracing."""


_ctx: ContextVar[RuntimeContext | None] = ContextVar("runtime_context", default=None)


def set_context(ctx: RuntimeContext) -> None:
    """Set the runtime context for the current async task."""
    _ctx.set(ctx)


def get_context() -> RuntimeContext | None:
    """Get the current runtime context, or None if not set."""
    return _ctx.get()


def get_firm_id() -> str:
    """Get the current firm_id from context, defaulting to 'default'."""
    ctx = _ctx.get()
    return ctx.firm_id if ctx else "default"
