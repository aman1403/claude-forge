"""Tests for the /custom-tools endpoint."""

import pytest


@pytest.mark.api
class TestCustomToolsAPI:
    async def test_list_returns_list(self, client):
        resp = await client.get("/custom-tools")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)
