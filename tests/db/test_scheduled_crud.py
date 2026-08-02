"""Tests for scheduled agent MCP tool CRUD operations."""

import pytest


@pytest.mark.db
class TestScheduledAgentsCRUD:
    async def test_create_with_valid_cron(self, db_pool):
        from backend.mcp_tools.scheduled_agents import create_scheduled_agent

        result = await create_scheduled_agent.handler({
            "name": "daily_report",
            "description": "Generate daily market report",
            "prompt": "Summarize the markets",
            "cron": "0 8 * * 1-5",
        })
        text = result["content"][0]["text"]
        assert "daily_report" in text
        assert "created" in text.lower()

    async def test_create_with_invalid_cron(self, db_pool):
        from backend.mcp_tools.scheduled_agents import create_scheduled_agent

        result = await create_scheduled_agent.handler({
            "name": "bad_cron",
            "description": "test",
            "prompt": "test",
            "cron": "not valid cron",
        })
        text = result["content"][0]["text"]
        assert "Invalid" in text

    async def test_list_agents_empty(self, db_pool):
        from backend.mcp_tools.scheduled_agents import list_scheduled_agents

        result = await list_scheduled_agents.handler({})
        assert "No scheduled agents" in result["content"][0]["text"]

    async def test_list_agents_after_create(self, db_pool):
        from backend.mcp_tools.scheduled_agents import create_scheduled_agent, list_scheduled_agents

        await create_scheduled_agent.handler({
            "name": "test_agent",
            "description": "A test",
            "prompt": "Do something",
            "cron": "0 9 * * 1",
        })

        result = await list_scheduled_agents.handler({})
        text = result["content"][0]["text"]
        assert "test_agent" in text
        assert "0 9 * * 1" in text

    async def test_update_agent_cron(self, db_pool):
        from backend.mcp_tools.scheduled_agents import (
            create_scheduled_agent, update_scheduled_agent, list_scheduled_agents,
        )

        await create_scheduled_agent.handler({
            "name": "updatable",
            "description": "test",
            "prompt": "hello",
            "cron": "0 8 * * *",
        })

        result = await update_scheduled_agent.handler({
            "name": "updatable",
            "cron": "0 12 * * *",
        })
        assert "Updated" in result["content"][0]["text"]

    async def test_update_nonexistent_agent(self, db_pool):
        from backend.mcp_tools.scheduled_agents import update_scheduled_agent

        result = await update_scheduled_agent.handler({
            "name": "ghost_agent",
            "prompt": "new prompt",
        })
        assert "No scheduled agent" in result["content"][0]["text"]

    async def test_delete_agent(self, db_pool):
        from backend.mcp_tools.scheduled_agents import (
            create_scheduled_agent, delete_scheduled_agent, list_scheduled_agents,
        )

        await create_scheduled_agent.handler({
            "name": "deletable",
            "description": "x",
            "prompt": "y",
            "cron": "0 8 * * *",
        })
        result = await delete_scheduled_agent.handler({"name": "deletable"})
        assert "Deleted" in result["content"][0]["text"]

        result = await list_scheduled_agents.handler({})
        assert "deletable" not in result["content"][0]["text"]

    async def test_delete_nonexistent(self, db_pool):
        from backend.mcp_tools.scheduled_agents import delete_scheduled_agent

        result = await delete_scheduled_agent.handler({"name": "nope"})
        assert "No scheduled agent" in result["content"][0]["text"]

    async def test_get_runs_empty(self, db_pool):
        from backend.mcp_tools.scheduled_agents import create_scheduled_agent, get_scheduled_runs

        await create_scheduled_agent.handler({
            "name": "no_runs_agent",
            "description": "x",
            "prompt": "y",
            "cron": "0 8 * * *",
        })

        result = await get_scheduled_runs.handler({"name": "no_runs_agent", "limit": 5})
        assert "No runs found" in result["content"][0]["text"]
