"""Framework database helpers — shared by all features and MCP tool modules.

Provides fetch(), execute(), fetch_val(), and rows_to_text() that use the
connection pool from backend.db.connection. Raises RuntimeError if the pool
is not initialized (no fallback to direct connections).
"""

import pandas as pd

from backend.db.connection import get_pool


async def fetch(sql: str, *args) -> list[dict]:
    """Execute a SELECT and return rows as list of dicts."""
    pool = get_pool()
    if pool is None:
        raise RuntimeError("Database not configured — call init_pool() first or set db_dsn in FrameworkConfig")
    async with pool.acquire() as conn:
        rows = await conn.fetch(sql, *args)
        return [dict(r) for r in rows]


async def execute(sql: str, *args) -> str:
    """Run an INSERT/UPDATE/DELETE and return the command tag (e.g. 'INSERT 0 1')."""
    pool = get_pool()
    if pool is None:
        raise RuntimeError("Database not configured — call init_pool() first or set db_dsn in FrameworkConfig")
    async with pool.acquire() as conn:
        return await conn.execute(sql, *args)


async def fetch_val(sql: str, *args):
    """Return the first column of the first row, or None."""
    pool = get_pool()
    if pool is None:
        raise RuntimeError("Database not configured — call init_pool() first or set db_dsn in FrameworkConfig")
    async with pool.acquire() as conn:
        return await conn.fetchval(sql, *args)


def rows_to_text(rows: list[dict], label: str) -> dict:
    """Format rows as a markdown table for MCP tool output."""
    if not rows:
        return {"content": [{"type": "text", "text": f"No {label} found."}]}
    df = pd.DataFrame(rows)
    return {
        "content": [
            {
                "type": "text",
                "text": f"{label}: {len(rows)} rows\n\n{df.to_markdown(index=False)}",
            }
        ]
    }
