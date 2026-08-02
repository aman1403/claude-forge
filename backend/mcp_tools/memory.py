"""Long-term memory MCP tools — persist facts, preferences, and feedback across sessions.

Backed by the copilot_memory table in the existing bespoke PostgreSQL database.
Key format convention: 'category:subject:detail'
  e.g. 'client:chen:risk_profile', 'firm:style:memo_format', 'user:pref:output_length'
"""

import json

from claude_agent_sdk import tool, create_sdk_mcp_server

from backend.mcp_tools._db import fetch as _fetch, execute as _execute

FIRM_ID = "default"  # Legacy default; use create_memory_tools(firm_id=...) to override


def _text(msg: str) -> dict:
    return {"content": [{"type": "text", "text": msg}]}


@tool(
    "save_memory",
    "Save information to long-term memory that persists across conversations. "
    "Use this to remember client details, user preferences, firm style guides, "
    "analysis patterns, or feedback. "
    "Key format: 'category:subject:detail' "
    "(e.g. 'client:chen:risk_profile', 'firm:style:memo_format'). "
    "memory_type is one of: fact, user_pref, style_profile, feedback.",
    {"key": str, "value": str, "memory_type": str},
)
async def save_memory(args):
    key = args["key"]
    value = args["value"]
    memory_type = args.get("memory_type", "fact")

    await _execute(
        """
        INSERT INTO copilot_memory (firm_id, key, value, memory_type, updated_at)
        VALUES ($1, $2, $3, $4, now())
        ON CONFLICT (firm_id, key)
        DO UPDATE SET value = $3, memory_type = $4, updated_at = now()
        """,
        FIRM_ID,
        key,
        json.dumps({"content": value}),
        memory_type,
    )
    return _text(f"Saved to memory: {key}")


@tool(
    "recall_memory",
    "Search long-term memory by keyword. Returns all memories whose key or value "
    "matches the search term. Use broad terms for wider results "
    "(e.g. 'chen', 'style', 'risk').",
    {"search": str},
)
async def recall_memory(args):
    search = args["search"]
    rows = await _fetch(
        """
        SELECT key, value, memory_type, updated_at
        FROM copilot_memory
        WHERE firm_id = $1
          AND (key ILIKE $2 OR value::text ILIKE $2)
        ORDER BY updated_at DESC
        LIMIT 20
        """,
        FIRM_ID,
        f"%{search}%",
    )

    if not rows:
        return _text(f"No memories found matching '{search}'")

    lines = []
    for r in rows:
        content = json.loads(r["value"])["content"]
        lines.append(f"- **{r['key']}** ({r['memory_type']}): {content}")
    return _text(f"Memories matching '{search}':\n\n" + "\n".join(lines))


@tool(
    "list_memories",
    "List all saved memories, optionally filtered by type. "
    "Valid types: fact, user_pref, style_profile, feedback. "
    "Pass empty string to list all.",
    {"memory_type": str},
)
async def list_memories(args):
    memory_type = args.get("memory_type", "")

    if memory_type:
        rows = await _fetch(
            """
            SELECT key, memory_type, updated_at
            FROM copilot_memory
            WHERE firm_id = $1 AND memory_type = $2
            ORDER BY key
            """,
            FIRM_ID,
            memory_type,
        )
    else:
        rows = await _fetch(
            """
            SELECT key, memory_type, updated_at
            FROM copilot_memory
            WHERE firm_id = $1
            ORDER BY key
            """,
            FIRM_ID,
        )

    if not rows:
        return _text("No memories stored.")

    lines = [f"- {r['key']} ({r['memory_type']})" for r in rows]
    return _text(f"Stored memories ({len(rows)}):\n\n" + "\n".join(lines))


@tool(
    "delete_memory",
    "Delete a specific memory by its exact key. "
    "Use list_memories or recall_memory first to find the key.",
    {"key": str},
)
async def delete_memory(args):
    key = args["key"]
    tag = await _execute(
        "DELETE FROM copilot_memory WHERE firm_id = $1 AND key = $2",
        FIRM_ID,
        key,
    )
    deleted = tag == "DELETE 1"
    if deleted:
        return _text(f"Deleted memory: {key}")
    return _text(f"No memory found with key: {key}")


def create_memory_tools(firm_id: str = "default"):
    """Create an SDK MCP server with long-term memory tools.

    Args:
        firm_id: Tenant isolation key. Defaults to "default".
    """
    global FIRM_ID
    FIRM_ID = firm_id
    return create_sdk_mcp_server(
        "memory",
        tools=[save_memory, recall_memory, list_memories, delete_memory],
    )
