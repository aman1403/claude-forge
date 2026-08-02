"""Tests for the /skills endpoint."""

import pytest


@pytest.mark.api
class TestSkillsAPI:
    async def test_skills_returns_list(self, client):
        resp = await client.get("/skills")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    async def test_skills_empty_initially(self, client):
        resp = await client.get("/skills")
        assert resp.json() == []

    async def test_skills_after_insert(self, client, db_pool):
        """Insert a skill directly and verify the endpoint returns it."""
        async with db_pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO copilot_skills (firm_id, name, artifact_type, description) "
                "VALUES ('default', 'test_skill', 'memo', 'A test skill')"
            )

        resp = await client.get("/skills")
        skills = resp.json()
        assert len(skills) >= 1
        names = [s["name"] for s in skills]
        assert "test_skill" in names
