"""Tests for database schema application."""

import pytest
from pathlib import Path

SCHEMA_PATH = Path(__file__).resolve().parent.parent.parent / "backend" / "db" / "schema.sql"


@pytest.mark.db
class TestSchemaApplication:
    async def test_schema_applies_without_error(self, db_pool):
        """Schema should apply cleanly to a fresh database."""
        # db_pool fixture already applied the schema; just verify it didn't error
        async with db_pool.acquire() as conn:
            result = await conn.fetchval("SELECT 1")
            assert result == 1

    async def test_schema_is_idempotent(self, db_pool):
        """Applying schema a second time should not error (CREATE IF NOT EXISTS)."""
        async with db_pool.acquire() as conn:
            sql = SCHEMA_PATH.read_text()
            await conn.execute(sql)  # second application
            result = await conn.fetchval("SELECT 1")
            assert result == 1

    async def test_all_tables_exist(self, db_pool):
        expected_tables = {
            "copilot_audit_log",
            "copilot_memory",
            "copilot_skills",
            "copilot_paper_trades",
            "copilot_paper_positions",
            "copilot_custom_tools",
            "copilot_scheduled_agents",
            "copilot_scheduled_runs",
            "copilot_chat_sessions",
        }
        async with db_pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public' AND table_name LIKE 'copilot_%'"
            )
            actual_tables = {r["table_name"] for r in rows}
            assert expected_tables.issubset(actual_tables), (
                f"Missing tables: {expected_tables - actual_tables}"
            )

    async def test_indexes_exist(self, db_pool):
        expected_indexes = [
            "idx_copilot_audit_session",
            "idx_copilot_audit_created",
            "idx_copilot_audit_tool",
            "idx_scheduled_runs_agent",
            "idx_scheduled_runs_started",
            "idx_chat_sessions_firm",
        ]
        async with db_pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT indexname FROM pg_indexes WHERE schemaname = 'public'"
            )
            actual_indexes = {r["indexname"] for r in rows}
            for idx in expected_indexes:
                assert idx in actual_indexes, f"Missing index: {idx}"
