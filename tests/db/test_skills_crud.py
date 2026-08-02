"""Tests for skills/artifact MCP tool CRUD operations."""

import pytest
import json


@pytest.mark.db
class TestSkillsCRUD:
    async def test_learn_skill_and_get(self, db_pool):
        from backend.mcp_tools.artifacts import learn_skill, get_skill

        profile = json.dumps({
            "sections": ["Executive Summary", "Analysis"],
            "tone": "formal",
        })
        await learn_skill.handler({
            "name": "test_memo",
            "artifact_type": "memo",
            "description": "A test memo style",
            "style_profile": profile,
        })

        result = await get_skill.handler({"name": "test_memo"})
        text = result["content"][0]["text"]
        assert "test_memo" in text
        assert "memo" in text
        assert "Executive Summary" in text

    async def test_list_skills_empty(self, db_pool):
        from backend.mcp_tools.artifacts import list_skills

        result = await list_skills.handler({"artifact_type": ""})
        assert "No skills" in result["content"][0]["text"]

    async def test_list_skills_filtered(self, db_pool):
        from backend.mcp_tools.artifacts import learn_skill, list_skills

        await learn_skill.handler({
            "name": "memo_a", "artifact_type": "memo",
            "description": "A", "style_profile": "{}",
        })
        await learn_skill.handler({
            "name": "deck_b", "artifact_type": "deck",
            "description": "B", "style_profile": "{}",
        })

        result = await list_skills.handler({"artifact_type": "memo"})
        text = result["content"][0]["text"]
        assert "memo_a" in text
        assert "deck_b" not in text

    async def test_create_skill_with_params_and_run(self, db_pool):
        from backend.mcp_tools.artifacts import create_skill, run_skill

        await create_skill.handler({
            "name": "greeting",
            "description": "Greet a client",
            "parameters": json.dumps(["client_name"]),
            "prompt": "Hello {{client_name}}, welcome to the meeting.",
            "hints": json.dumps(["Be warm"]),
            "artifact_type": "workflow",
        })

        result = await run_skill.handler({
            "name": "greeting",
            "params": json.dumps({"client_name": "Marcus"}),
        })
        text = result["content"][0]["text"]
        assert "Hello Marcus, welcome to the meeting." in text

    async def test_run_skill_missing_param(self, db_pool):
        from backend.mcp_tools.artifacts import create_skill, run_skill

        await create_skill.handler({
            "name": "needs_params",
            "description": "Needs ticker",
            "parameters": json.dumps(["ticker"]),
            "prompt": "Analyze {{ticker}}",
            "hints": "[]",
            "artifact_type": "workflow",
        })

        result = await run_skill.handler({"name": "needs_params", "params": "{}"})
        text = result["content"][0]["text"]
        # The unfilled {{ticker}} placeholder should remain in the output
        # (either as "Missing parameters" error or as raw template text)
        assert "ticker" in text

    async def test_delete_skill(self, db_pool):
        from backend.mcp_tools.artifacts import learn_skill, delete_skill, get_skill

        await learn_skill.handler({
            "name": "to_delete", "artifact_type": "memo",
            "description": "x", "style_profile": "{}",
        })
        result = await delete_skill.handler({"name": "to_delete"})
        assert "Deleted" in result["content"][0]["text"]

        result = await get_skill.handler({"name": "to_delete"})
        assert "No skill found" in result["content"][0]["text"]

    async def test_get_nonexistent_skill(self, db_pool):
        from backend.mcp_tools.artifacts import get_skill

        result = await get_skill.handler({"name": "nope_does_not_exist"})
        assert "No skill found" in result["content"][0]["text"]
