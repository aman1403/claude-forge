"""Tests for the shared DB helpers in backend/mcp_tools/_db.py."""

import pytest


@pytest.mark.db
class TestDbHelpers:
    async def test_fetch_returns_list_of_dicts(self, db_pool):
        from backend.mcp_tools._db import fetch

        rows = await fetch("SELECT 1 AS val, 'hello' AS msg")
        assert isinstance(rows, list)
        assert len(rows) == 1
        assert rows[0]["val"] == 1
        assert rows[0]["msg"] == "hello"

    async def test_fetch_empty_result(self, db_pool):
        from backend.mcp_tools._db import fetch

        rows = await fetch(
            "SELECT * FROM copilot_memory WHERE key = 'does_not_exist_xyz'"
        )
        assert rows == []

    async def test_execute_returns_command_tag(self, db_pool):
        from backend.mcp_tools._db import execute

        tag = await execute(
            "INSERT INTO copilot_memory (firm_id, key, value, memory_type) "
            "VALUES ('test', 'dbh_test', '{\"content\": \"x\"}'::jsonb, 'fact')"
        )
        assert "INSERT" in tag

    async def test_fetch_val_returns_scalar(self, db_pool):
        from backend.mcp_tools._db import fetch_val

        val = await fetch_val("SELECT 42")
        assert val == 42

    async def test_fetch_val_returns_none_for_empty(self, db_pool):
        from backend.mcp_tools._db import fetch_val

        val = await fetch_val(
            "SELECT id FROM copilot_memory WHERE key = 'nope_nope_nope'"
        )
        assert val is None

    async def test_fetch_with_parameters(self, db_pool):
        from backend.mcp_tools._db import execute, fetch

        await execute(
            "INSERT INTO copilot_memory (firm_id, key, value, memory_type) "
            "VALUES ($1, $2, $3, $4)",
            "test", "param_test", '{"content": "paramval"}', "fact",
        )
        rows = await fetch(
            "SELECT key FROM copilot_memory WHERE firm_id = $1 AND key = $2",
            "test", "param_test",
        )
        assert len(rows) == 1
        assert rows[0]["key"] == "param_test"
