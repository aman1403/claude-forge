"""Tests for memory MCP tool CRUD operations."""

import pytest
import json


@pytest.mark.db
class TestMemoryCRUD:
    async def test_save_and_recall(self, db_pool):
        from backend.mcp_tools.memory import save_memory, recall_memory

        await save_memory.handler({"key": "test:greeting", "value": "hello world", "memory_type": "fact"})
        result = await recall_memory.handler({"search": "greeting"})
        text = result["content"][0]["text"]
        assert "hello world" in text

    async def test_save_upserts_on_duplicate_key(self, db_pool):
        from backend.mcp_tools.memory import save_memory, recall_memory

        await save_memory.handler({"key": "test:val", "value": "v1", "memory_type": "fact"})
        await save_memory.handler({"key": "test:val", "value": "v2", "memory_type": "fact"})

        result = await recall_memory.handler({"search": "test:val"})
        text = result["content"][0]["text"]
        assert "v2" in text
        assert "v1" not in text  # v1 was overwritten by upsert

    async def test_recall_no_match_returns_not_found(self, db_pool):
        from backend.mcp_tools.memory import recall_memory

        result = await recall_memory.handler({"search": "nonexistent_zzzz"})
        text = result["content"][0]["text"]
        assert "No memories found" in text

    async def test_list_memories_empty(self, db_pool):
        from backend.mcp_tools.memory import list_memories

        result = await list_memories.handler({"memory_type": ""})
        text = result["content"][0]["text"]
        assert "No memories" in text

    async def test_list_memories_filtered_by_type(self, db_pool):
        from backend.mcp_tools.memory import save_memory, list_memories

        await save_memory.handler({"key": "pref:a", "value": "x", "memory_type": "user_pref"})
        await save_memory.handler({"key": "fact:b", "value": "y", "memory_type": "fact"})

        result = await list_memories.handler({"memory_type": "user_pref"})
        text = result["content"][0]["text"]
        assert "pref:a" in text
        assert "fact:b" not in text

    async def test_delete_memory(self, db_pool):
        from backend.mcp_tools.memory import save_memory, delete_memory, recall_memory

        await save_memory.handler({"key": "temp:delete_me", "value": "gone", "memory_type": "fact"})
        result = await delete_memory.handler({"key": "temp:delete_me"})
        assert "Deleted" in result["content"][0]["text"]

        recall_result = await recall_memory.handler({"search": "delete_me"})
        assert "No memories found" in recall_result["content"][0]["text"]

    async def test_delete_nonexistent_key(self, db_pool):
        from backend.mcp_tools.memory import delete_memory

        result = await delete_memory.handler({"key": "does_not_exist"})
        assert "No memory found" in result["content"][0]["text"]
