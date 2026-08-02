"""Tests for custom tool creator MCP tool CRUD operations."""

import pytest
import json


@pytest.mark.db
class TestCustomToolsCRUD:
    async def test_create_tool(self, db_pool):
        from backend.mcp_tools.tool_creator import create_custom_tool

        result = await create_custom_tool.handler({
            "name": "adder",
            "description": "Add two numbers",
            "code": 'def run(args):\n    return str(args["a"] + args["b"])',
            "parameters": json.dumps(["a", "b"]),
        })
        text = result["content"][0]["text"]
        assert "adder" in text
        assert "saved" in text.lower()

    async def test_create_tool_no_run_func(self, db_pool):
        from backend.mcp_tools.tool_creator import create_custom_tool

        result = await create_custom_tool.handler({
            "name": "bad_tool",
            "description": "Missing run",
            "code": "def helper(x): return x",
            "parameters": "[]",
        })
        text = result["content"][0]["text"]
        assert "Error" in text
        assert "run" in text.lower()

    async def test_create_tool_syntax_error(self, db_pool):
        from backend.mcp_tools.tool_creator import create_custom_tool

        result = await create_custom_tool.handler({
            "name": "syntax_bad",
            "description": "Bad syntax",
            "code": "def run(args:\n    return 'x'",
            "parameters": "[]",
        })
        text = result["content"][0]["text"]
        assert "syntax" in text.lower()

    async def test_list_tools_empty(self, db_pool):
        from backend.mcp_tools.tool_creator import list_custom_tools

        result = await list_custom_tools.handler({})
        assert "No custom tools" in result["content"][0]["text"]

    async def test_list_tools_after_create(self, db_pool):
        from backend.mcp_tools.tool_creator import create_custom_tool, list_custom_tools

        await create_custom_tool.handler({
            "name": "lister_test",
            "description": "A test tool",
            "code": 'def run(args):\n    return "ok"',
            "parameters": "[]",
        })

        result = await list_custom_tools.handler({})
        text = result["content"][0]["text"]
        assert "lister_test" in text

    async def test_get_tool(self, db_pool):
        from backend.mcp_tools.tool_creator import create_custom_tool, get_custom_tool

        await create_custom_tool.handler({
            "name": "getter_test",
            "description": "Get test",
            "code": 'def run(args):\n    return "hi"',
            "parameters": json.dumps(["x"]),
        })

        result = await get_custom_tool.handler({"name": "getter_test"})
        text = result["content"][0]["text"]
        assert "getter_test" in text
        assert "def run" in text

    async def test_get_nonexistent_tool(self, db_pool):
        from backend.mcp_tools.tool_creator import get_custom_tool

        result = await get_custom_tool.handler({"name": "no_such_tool"})
        assert "not found" in result["content"][0]["text"]

    async def test_run_tool(self, db_pool):
        from backend.mcp_tools.tool_creator import create_custom_tool, run_custom_tool

        await create_custom_tool.handler({
            "name": "math_tool",
            "description": "Multiply",
            "code": 'def run(args):\n    return str(int(args["x"]) * int(args["y"]))',
            "parameters": json.dumps(["x", "y"]),
        })

        result = await run_custom_tool.handler({
            "name": "math_tool",
            "arguments": json.dumps({"x": 6, "y": 7}),
        })
        text = result["content"][0]["text"]
        assert "42" in text

    async def test_run_nonexistent_tool(self, db_pool):
        from backend.mcp_tools.tool_creator import run_custom_tool

        result = await run_custom_tool.handler({
            "name": "ghost_tool",
            "arguments": "{}",
        })
        assert "not found" in result["content"][0]["text"]
