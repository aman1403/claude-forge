"""Root conftest — shared fixtures and pytest configuration."""

import os
import sys
from pathlib import Path

import pytest
import asyncpg

# Ensure the repo root is on sys.path so `backend.*` imports work
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


SCHEMA_PATH = ROOT / "backend" / "db" / "schema.sql"

COPILOT_TABLES = [
    "copilot_scheduled_runs",
    "copilot_scheduled_agents",
    "copilot_paper_positions",
    "copilot_paper_trades",
    "copilot_custom_tools",
    "copilot_skills",
    "copilot_memory",
    "copilot_audit_log",
    "copilot_chat_sessions",
]


# ---------------------------------------------------------------------------
# Postgres discovery — testcontainers or local
# ---------------------------------------------------------------------------

def _try_testcontainers():
    """Try to start a Postgres container. Returns (container, dsn) or (None, None)."""
    try:
        from testcontainers.postgres import PostgresContainer
        pg = PostgresContainer("postgres:16-alpine")
        pg.start()
        dsn = pg.get_connection_url().replace("+psycopg2", "")
        return pg, dsn
    except Exception:
        return None, None


def _try_local_postgres():
    """Try to connect to a local Postgres via TEST_DB_DSN or common defaults."""
    dsn = os.environ.get("TEST_DB_DSN")
    if dsn:
        return dsn
    for port in (5432, 5433):
        try:
            import socket
            s = socket.create_connection(("localhost", port), timeout=1)
            s.close()
            user = os.environ.get("USER", "postgres")
            return f"postgresql://{user}@localhost:{port}/postgres"
        except (OSError, ConnectionRefusedError):
            continue
    return None


_pg_container = None
_pg_dsn = None


def pytest_configure(config):
    global _pg_container, _pg_dsn
    container, dsn = _try_testcontainers()
    if dsn:
        _pg_container = container
        _pg_dsn = dsn
        return
    dsn = _try_local_postgres()
    if dsn:
        _pg_dsn = dsn


def pytest_unconfigure(config):
    global _pg_container
    if _pg_container is not None:
        try:
            _pg_container.stop()
        except Exception:
            pass
        _pg_container = None


# ---------------------------------------------------------------------------
# Shared db_pool fixture — used by both tests/db/ and tests/api/
# ---------------------------------------------------------------------------

@pytest.fixture()
async def db_pool(monkeypatch):
    """Create pool, apply schema, monkeypatch backend, yield, truncate, close.

    Skips if no PostgreSQL is available.
    """
    if _pg_dsn is None:
        pytest.skip("No PostgreSQL available (set TEST_DB_DSN or start Docker)")

    pool = await asyncpg.create_pool(_pg_dsn, min_size=1, max_size=5)

    async with pool.acquire() as conn:
        sql = SCHEMA_PATH.read_text()
        await conn.execute(sql)

    import backend.db.connection as conn_mod
    monkeypatch.setattr(conn_mod, "_pool", pool)

    yield pool

    async with pool.acquire() as conn:
        for table in COPILOT_TABLES:
            await conn.execute(f"TRUNCATE {table} CASCADE")

    await pool.close()
