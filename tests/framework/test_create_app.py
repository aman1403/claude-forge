"""Tests for the create_app() factory function."""

import pytest
import httpx

from backend.framework.config import FrameworkConfig
from backend.framework.app_factory import create_app


class TestCreateAppMinimal:
    """Test create_app with minimal config — no DB, no scheduler, no features."""

    @pytest.fixture()
    def minimal_app(self):
        cfg = FrameworkConfig(
            app_name="Test Agent",
            brand_name="Test",
            db_dsn=None,
            scheduler_enabled=False,
            features=[],
        )
        return create_app(cfg)

    @pytest.fixture()
    async def client(self, minimal_app):
        transport = httpx.ASGITransport(app=minimal_app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
            yield c

    async def test_health_endpoint(self, client):
        resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}

    async def test_config_endpoint_returns_custom_name(self, client):
        resp = await client.get("/config")
        assert resp.status_code == 200
        data = resp.json()
        assert data["app_name"] == "Test Agent"
        assert data["brand_name"] == "Test"

    async def test_config_features_empty(self, client):
        resp = await client.get("/config")
        assert resp.json()["features"] == {}

    async def test_skills_not_available_when_disabled(self, client):
        resp = await client.get("/skills")
        assert resp.status_code == 404

    async def test_scheduled_agents_not_available_when_disabled(self, client):
        resp = await client.get("/scheduled-agents")
        assert resp.status_code == 404

    async def test_custom_tools_not_available_when_disabled(self, client):
        resp = await client.get("/custom-tools")
        assert resp.status_code == 404

    async def test_integrations_not_available_when_disabled(self, client):
        resp = await client.get("/integrations")
        assert resp.status_code == 404


class TestCreateAppWithFeatures:
    """Test that enabling features registers their routes."""

    @pytest.fixture()
    def featured_app(self):
        cfg = FrameworkConfig(
            app_name="Featured Agent",
            db_dsn=None,
            scheduler_enabled=False,
            features=["skills", "custom_tools", "integrations", "feedback"],
        )
        return create_app(cfg)

    @pytest.fixture()
    async def client(self, featured_app):
        transport = httpx.ASGITransport(app=featured_app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
            yield c

    async def test_skills_available(self, client):
        resp = await client.get("/skills")
        # Returns 200 with empty list (no DB, but endpoint exists)
        assert resp.status_code == 200

    async def test_custom_tools_available(self, client):
        resp = await client.get("/custom-tools")
        assert resp.status_code == 200

    async def test_integrations_available(self, client):
        resp = await client.get("/integrations")
        assert resp.status_code == 200

    async def test_config_shows_enabled_features(self, client):
        resp = await client.get("/config")
        features = resp.json()["features"]
        assert features.get("skills") is True
        assert features.get("custom_tools") is True
        assert features.get("integrations") is True


class TestCreateAppBranding:
    """Test that branding is config-driven."""

    @pytest.fixture()
    def branded_app(self):
        cfg = FrameworkConfig(
            app_name="Acme Intelligence",
            brand_name="Acme",
            description="Enterprise AI assistant",
            sidebar_tabs=[{"key": "chats", "label": "Conversations", "icon": "chat"}],
            quick_actions=[{"title": "Search", "prompt": "Search for...", "description": "Search", "icon": "search"}],
            features=[],
        )
        return create_app(cfg)

    @pytest.fixture()
    async def client(self, branded_app):
        transport = httpx.ASGITransport(app=branded_app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
            yield c

    async def test_config_returns_custom_branding(self, client):
        resp = await client.get("/config")
        data = resp.json()
        assert data["app_name"] == "Acme Intelligence"
        assert data["brand_name"] == "Acme"
        assert data["description"] == "Enterprise AI assistant"

    async def test_config_returns_custom_sidebar_tabs(self, client):
        resp = await client.get("/config")
        tabs = resp.json()["sidebar_tabs"]
        assert len(tabs) == 1
        assert tabs[0]["label"] == "Conversations"

    async def test_config_returns_custom_quick_actions(self, client):
        resp = await client.get("/config")
        actions = resp.json()["quick_actions"]
        assert len(actions) == 1
        assert actions[0]["title"] == "Search"
