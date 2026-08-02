"""Tests for the /scheduled-agents endpoint."""

import pytest


@pytest.mark.api
class TestScheduledAgentsAPI:
    async def test_list_returns_list(self, client):
        resp = await client.get("/scheduled-agents")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    async def test_list_empty_initially(self, client):
        resp = await client.get("/scheduled-agents")
        assert resp.json() == []
