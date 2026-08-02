"""Scheduled agents MCP tools — create, manage, and inspect recurring agent runs.

Backed by copilot_scheduled_agents and copilot_scheduled_runs tables.
"""

from datetime import datetime, timezone

from croniter import croniter
from claude_agent_sdk import tool, create_sdk_mcp_server

from backend.mcp_tools._db import fetch as _fetch, execute as _execute

FIRM_ID = "default"  # Legacy default; use create_scheduled_agent_tools(firm_id=...) to override


def _text(msg: str) -> dict:
    return {"content": [{"type": "text", "text": msg}]}


def _validate_cron(expr: str) -> str | None:
    try:
        croniter(expr)
        return None
    except (ValueError, KeyError) as e:
        return str(e)


@tool(
    "create_scheduled_agent",
    "Create a new scheduled agent that runs a prompt on a cron schedule. "
    "The agent executes with full tool access (data lake, client data, portfolio, etc). "
    "cron uses standard 5-field format: minute hour day-of-month month day-of-week. "
    "Examples: '0 8 * * 1-5' (weekdays 8am), '0 9 * * 1' (Mondays 9am), '0 */6 * * *' (every 6h).",
    {"name": str, "description": str, "prompt": str, "cron": str},
)
async def create_scheduled_agent(args):
    name = args["name"]
    desc = args.get("description", "")
    prompt = args["prompt"]
    cron_expr = args["cron"]

    err = _validate_cron(cron_expr)
    if err:
        return _text(f"Invalid cron expression '{cron_expr}': {err}")

    nxt = croniter(cron_expr, datetime.now().astimezone()).get_next(datetime)

    await _execute(
        """
        INSERT INTO copilot_scheduled_agents
            (firm_id, name, description, prompt, cron, next_run_at)
        VALUES ($1, $2, $3, $4, $5, $6)
        ON CONFLICT (firm_id, name)
        DO UPDATE SET description = $3, prompt = $4, cron = $5,
                      next_run_at = $6, updated_at = now()
        """,
        FIRM_ID, name, desc, prompt, cron_expr, nxt,
    )
    return _text(
        f"Scheduled agent '{name}' created. "
        f"Cron: {cron_expr}. Next run: {nxt.strftime('%Y-%m-%d %H:%M UTC')}."
    )


@tool(
    "list_scheduled_agents",
    "List all scheduled agents with their status, cron schedule, and last run info.",
    {},
)
async def list_scheduled_agents(args):
    rows = await _fetch(
        """
        SELECT a.id, a.name, a.description, a.cron, a.enabled,
               a.last_run_at, a.next_run_at,
               r.status as last_status, r.duration_ms as last_duration
        FROM copilot_scheduled_agents a
        LEFT JOIN LATERAL (
            SELECT status, duration_ms
            FROM copilot_scheduled_runs
            WHERE agent_id = a.id
            ORDER BY started_at DESC LIMIT 1
        ) r ON true
        WHERE a.firm_id = $1
        ORDER BY a.name
        """,
        FIRM_ID,
    )

    if not rows:
        return _text("No scheduled agents configured.")

    lines = []
    for r in rows:
        status = "enabled" if r["enabled"] else "disabled"
        last = r["last_run_at"]
        last_str = last.strftime("%Y-%m-%d %H:%M") if last else "never"
        nxt = r["next_run_at"]
        nxt_str = nxt.strftime("%Y-%m-%d %H:%M") if nxt else "n/a"
        lines.append(
            f"- **{r['name']}** [{status}] cron={r['cron']} "
            f"last={last_str} next={nxt_str} "
            f"({r['description'] or 'no description'})"
        )
    return _text(f"Scheduled agents ({len(rows)}):\n\n" + "\n".join(lines))


@tool(
    "update_scheduled_agent",
    "Update a scheduled agent's prompt, cron, description, or enabled state. "
    "Pass only the fields you want to change. Use exact agent name.",
    {"name": str, "prompt": str, "cron": str, "description": str, "enabled": bool},
)
async def update_scheduled_agent(args):
    name = args["name"]

    existing = await _fetch(
        "SELECT id, cron FROM copilot_scheduled_agents WHERE firm_id = $1 AND name = $2",
        FIRM_ID, name,
    )
    if not existing:
        return _text(f"No scheduled agent named '{name}'")

    sets = []
    params = []
    idx = 1

    for field in ("prompt", "description"):
        if field in args and args[field]:
            idx += 1
            sets.append(f"{field} = ${idx}")
            params.append(args[field])

    if "cron" in args and args["cron"]:
        err = _validate_cron(args["cron"])
        if err:
            return _text(f"Invalid cron expression: {err}")
        idx += 1
        sets.append(f"cron = ${idx}")
        params.append(args["cron"])
        nxt = croniter(args["cron"], datetime.now().astimezone()).get_next(datetime)
        idx += 1
        sets.append(f"next_run_at = ${idx}")
        params.append(nxt)

    if "enabled" in args:
        idx += 1
        sets.append(f"enabled = ${idx}")
        params.append(args["enabled"])

    if not sets:
        return _text("No fields to update.")

    sets.append("updated_at = now()")
    idx += 1
    where = f"WHERE firm_id = $1 AND name = ${idx}"
    params.append(name)
    sql = f"UPDATE copilot_scheduled_agents SET {', '.join(sets)} {where}"
    await _execute(sql, FIRM_ID, *params)
    return _text(f"Updated scheduled agent '{name}'.")


@tool(
    "delete_scheduled_agent",
    "Delete a scheduled agent by name. This also removes all run history.",
    {"name": str},
)
async def delete_scheduled_agent(args):
    name = args["name"]
    tag = await _execute(
        "DELETE FROM copilot_scheduled_agents WHERE firm_id = $1 AND name = $2",
        FIRM_ID, name,
    )
    if tag == "DELETE 1":
        return _text(f"Deleted scheduled agent '{name}' and all its run history.")
    return _text(f"No scheduled agent named '{name}'.")


@tool(
    "get_scheduled_runs",
    "Get recent run history for a scheduled agent. Shows status, duration, and result summary.",
    {"name": str, "limit": int},
)
async def get_scheduled_runs(args):
    name = args["name"]
    limit = min(args.get("limit", 5) or 5, 20)

    rows = await _fetch(
        """
        SELECT r.id, r.status, r.result, r.started_at, r.finished_at, r.duration_ms
        FROM copilot_scheduled_runs r
        JOIN copilot_scheduled_agents a ON a.id = r.agent_id
        WHERE a.firm_id = $1 AND a.name = $2
        ORDER BY r.started_at DESC
        LIMIT $3
        """,
        FIRM_ID, name, limit,
    )

    if not rows:
        return _text(f"No runs found for agent '{name}'.")

    lines = []
    for r in rows:
        ts = r["started_at"].strftime("%Y-%m-%d %H:%M")
        dur = f"{r['duration_ms']}ms" if r["duration_ms"] else "running"
        preview = (r["result"] or "")[:200]
        lines.append(f"**Run {r['id']}** [{r['status']}] {ts} ({dur})\n  {preview}")

    return _text(f"Recent runs for '{name}':\n\n" + "\n\n".join(lines))


def create_scheduled_agent_tools(firm_id: str = "default"):
    global FIRM_ID
    FIRM_ID = firm_id
    return create_sdk_mcp_server(
        "scheduled-agents",
        tools=[
            create_scheduled_agent,
            list_scheduled_agents,
            update_scheduled_agent,
            delete_scheduled_agent,
            get_scheduled_runs,
        ],
    )
