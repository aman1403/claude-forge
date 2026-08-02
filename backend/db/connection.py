"""Async PostgreSQL connection pool manager.

Pure pool lifecycle — init, close, get. Schema application and seeding
are handled by the framework's lifespan via Feature modules.
"""

import logging
from pathlib import Path
from urllib.parse import quote

import asyncpg

from backend.config import RDS_HOST, RDS_PORT, RDS_DATABASE, RDS_USERNAME, RDS_PASSWORD

log = logging.getLogger(__name__)

_pool: asyncpg.Pool | None = None

SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def _build_dsn() -> str | None:
    if not RDS_USERNAME:
        return None
    return (
        f"postgresql://{quote(RDS_USERNAME, safe='')}:{quote(RDS_PASSWORD, safe='')}"
        f"@{RDS_HOST}:{RDS_PORT}/{RDS_DATABASE}"
    )


async def init_pool() -> asyncpg.Pool | None:
    """Create the connection pool and apply the base copilot schema.

    Returns None if RDS credentials are not configured.
    """
    global _pool
    if _pool is not None:
        return _pool

    dsn = _build_dsn()
    if not dsn:
        log.warning("RDS credentials not set — PostgreSQL features disabled")
        return None

    _pool = await asyncpg.create_pool(dsn, min_size=2, max_size=10)

    # Apply the base schema (all copilot_ tables)
    async with _pool.acquire() as conn:
        sql = SCHEMA_PATH.read_text()
        await conn.execute(sql)

    log.info("PostgreSQL pool initialised (host=%s, db=%s)", RDS_HOST, RDS_DATABASE)
    return _pool


async def close_pool():
    """Drain and close the connection pool."""
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


def get_pool() -> asyncpg.Pool | None:
    """Return the current pool (None if not initialised)."""
    return _pool
