"""Background scheduler for recurring agent runs.

Polls the copilot_scheduled_agents table every 30 seconds, executes due
agents, and records results in copilot_scheduled_runs.

Cron expressions are interpreted in server-local time (matching user intent).
Session IDs are prefixed with 'scheduled-' so they can be filtered from
the interactive chat history.
"""

import asyncio
import logging
import time
from datetime import datetime
from uuid import uuid4

from croniter import croniter

from backend.agent import run_agent
from backend.mcp_tools._db import fetch, execute, fetch_val

log = logging.getLogger(__name__)

POLL_INTERVAL = 30
SESSION_PREFIX = "scheduled-"
PROMPT_MARKER = "[scheduled-agent-run] "

_task: asyncio.Task | None = None
_running_agents: set[int] = set()


def _next_fire(cron_expr: str) -> datetime:
    """Compute next fire time in server-local timezone (timezone-aware)."""
    return croniter(cron_expr, datetime.now().astimezone()).get_next(datetime)


async def _sync_next_run_times():
    agents = await fetch(
        "SELECT id, cron FROM copilot_scheduled_agents WHERE enabled = true"
    )
    for agent in agents:
        nxt = _next_fire(agent["cron"])
        await execute(
            "UPDATE copilot_scheduled_agents SET next_run_at = $1 WHERE id = $2",
            nxt, agent["id"],
        )


def is_running(agent_id: int) -> bool:
    return agent_id in _running_agents


async def run_scheduled_agent(agent_id: int) -> int:
    """Execute a single scheduled agent run. Returns the run ID."""
    if agent_id in _running_agents:
        raise RuntimeError(f"Agent {agent_id} is already running")
    _running_agents.add(agent_id)  # claim slot before any await to prevent TOCTOU race

    start = time.monotonic()
    result_parts: list[str] = []
    status = "completed"

    try:
        row = await fetch(
            "SELECT id, name, prompt, cron FROM copilot_scheduled_agents WHERE id = $1",
            agent_id,
        )
        if not row:
            raise ValueError(f"Scheduled agent {agent_id} not found")

        agent = row[0]
        sid = f"{SESSION_PREFIX}{uuid4()}"
        run_id = await fetch_val(
            "INSERT INTO copilot_scheduled_runs (agent_id, status, session_id) "
            "VALUES ($1, 'running', $2) RETURNING id",
            agent_id, sid,
        )

        try:
            async for _, message in run_agent(PROMPT_MARKER + agent["prompt"], sid):
                if hasattr(message, "content"):
                    for block in getattr(message, "content", []):
                        if hasattr(block, "text"):
                            result_parts.append(block.text)
        except Exception as exc:
            status = "failed"
            result_parts.append(f"Error: {exc}")
            log.exception("Scheduled agent '%s' failed", agent["name"])

        elapsed = int((time.monotonic() - start) * 1000)
        result_text = "\n".join(result_parts)[:50000]

        await execute(
            "UPDATE copilot_scheduled_runs "
            "SET status = $1, result = $2, finished_at = now(), duration_ms = $3 "
            "WHERE id = $4",
            status, result_text, elapsed, run_id,
        )

        nxt = _next_fire(agent["cron"])
        await execute(
            "UPDATE copilot_scheduled_agents "
            "SET last_run_at = now(), next_run_at = $1, updated_at = now() "
            "WHERE id = $2",
            nxt, agent_id,
        )

        log.info(
            "Scheduled agent '%s' %s in %dms",
            agent["name"], status, elapsed,
        )
        return run_id
    finally:
        _running_agents.discard(agent_id)


async def _poll_loop():
    await _sync_next_run_times()

    while True:
        try:
            due = await fetch(
                "SELECT id FROM copilot_scheduled_agents "
                "WHERE enabled = true AND next_run_at <= now()"
            )
            for agent in due:
                aid = agent["id"]
                if aid in _running_agents:
                    continue
                asyncio.create_task(_safe_run(aid))
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("Scheduler poll error")

        await asyncio.sleep(POLL_INTERVAL)


async def _safe_run(agent_id: int):
    try:
        await run_scheduled_agent(agent_id)
    except Exception:
        log.exception("Scheduled run failed for agent %d", agent_id)


def start_scheduler():
    global _task
    if _task is not None:
        return
    _task = asyncio.create_task(_poll_loop())
    log.info("Scheduler started (poll every %ds)", POLL_INTERVAL)


async def stop_scheduler():
    global _task
    if _task is None:
        return
    _task.cancel()
    try:
        await _task
    except asyncio.CancelledError:
        pass
    _task = None
    log.info("Scheduler stopped")
