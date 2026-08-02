"""Tests for the /config endpoint."""

import pytest


@pytest.mark.api
class TestConfigAPI:
    async def test_config_returns_200(self, client_no_db):
        resp = await client_no_db.get("/config")
        assert resp.status_code == 200

    async def test_config_has_required_fields(self, client_no_db):
        resp = await client_no_db.get("/config")
        data = resp.json()
        assert "app_name" in data
        assert "brand_name" in data
        assert "sidebar_tabs" in data
        assert "quick_actions" in data
        assert "features" in data

    async def test_config_returns_default_values(self, client_no_db):
        """The default main.py config should return Claude Forge branding."""
        resp = await client_no_db.get("/config")
        data = resp.json()
        assert data["app_name"] == "Claude Forge"
        assert data["brand_name"] == "Forge"

    async def test_config_sidebar_tabs_are_list(self, client_no_db):
        resp = await client_no_db.get("/config")
        tabs = resp.json()["sidebar_tabs"]
        assert isinstance(tabs, list)
        assert len(tabs) > 0
        for tab in tabs:
            assert "key" in tab
            assert "label" in tab

    async def test_config_quick_actions_are_list(self, client_no_db):
        resp = await client_no_db.get("/config")
        actions = resp.json()["quick_actions"]
        assert isinstance(actions, list)
        assert len(actions) > 0
        for action in actions:
            assert "title" in action
            assert "prompt" in action

    async def test_config_features_dict(self, client_no_db):
        resp = await client_no_db.get("/config")
        features = resp.json()["features"]
        assert isinstance(features, dict)
        assert features.get("skills") is True
        assert features.get("scheduled_agents") is True
