"""Tests for the /integrations endpoint."""

import pytest


@pytest.mark.api
class TestIntegrationsAPI:
    async def test_returns_list(self, client_no_db):
        resp = await client_no_db.get("/integrations")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)

    async def test_each_integration_has_required_fields(self, client_no_db):
        resp = await client_no_db.get("/integrations")
        for item in resp.json():
            assert "name" in item
            assert "key" in item
            assert "description" in item
            assert "connected" in item

    async def test_known_integrations_present(self, client_no_db):
        resp = await client_no_db.get("/integrations")
        keys = {item["key"] for item in resp.json()}
        assert "gmail" in keys
