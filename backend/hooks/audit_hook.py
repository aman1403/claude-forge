"""Audit hook — logs every tool call to copilot_audit_log."""

import json
import logging
import time
from contextvars import ContextVar

from backend.db.connection import get_pool

log = logging.getLogger(__name__)

# Maps tool_use_id -> monotonic start time. Entries are normally removed by the
# post-hook; stale entries (orphaned by cancellation/exceptions) are pruned after
# this TTL to prevent unbounded growth.
_start_times: dict[str, float] = {}
_START_TIME_TTL_S = 300  # 5 minutes

# Captures the SDK's real session_id for the *current request* only.
# Using a ContextVar makes this scoped to each async task so that concurrent
# /chat requests cannot overwrite each other's session ID.
sdk_session_id_var: ContextVar[str | None] = ContextVar("sdk_session_id", default=None)


def _prune_stale_start_times() -> None:
    """Remove entries older than _START_TIME_TTL_S."""
    cutoff = time.monotonic() - _START_TIME_TTL_S
    stale = [k for k, v in _start_times.items() if v < cutoff]
    for k in stale:
        del _start_times[k]
    if stale:
        log.debug("Pruned %d stale audit start-time entries", len(stale))


MAX_OUTPUT_LEN = 4000


async def audit_pre_tool_hook(input_data, tool_use_id, context):
    """Record start time before tool execution."""
    _prune_stale_start_times()
    if tool_use_id:
        _start_times[tool_use_id] = time.monotonic()
    # Capture the SDK's real session_id into the request-scoped ContextVar
    sid = input_data.get("session_id")
    if sid:
        sdk_session_id_var.set(sid)
    return {}


async def audit_post_tool_hook(input_data, tool_use_id, context):
    """Write audit entry to copilot_audit_log after each tool call."""
    pool = get_pool()
    if pool is None:
        return {}

    duration_ms = None
    if tool_use_id and tool_use_id in _start_times:
        duration_ms = int((time.monotonic() - _start_times.pop(tool_use_id)) * 1000)

    tool_name = input_data.get("tool_name", "unknown")
    tool_input = input_data.get("tool_input", {})
    tool_response = input_data.get("tool_response")
    session_id = input_data.get("session_id", "")
    agent_id = input_data.get("agent_id")

    output_str = str(tool_response)[:MAX_OUTPUT_LEN] if tool_response else None

    try:
        async with pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO copilot_audit_log
                    (session_id, tool_use_id, tool_name, tool_input, tool_output,
                     agent_id, duration_ms)
                VALUES ($1, $2, $3, $4::jsonb, $5::jsonb, $6, $7)
                """,
                session_id,
                tool_use_id,
                tool_name,
                json.dumps(tool_input) if tool_input else None,
                json.dumps({"text": output_str}) if output_str else None,
                agent_id,
                duration_ms,
            )
    except Exception:
        log.exception("Failed to write audit log for tool=%s", tool_name)

    return {}
