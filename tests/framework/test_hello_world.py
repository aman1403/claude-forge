"""Test that the hello-world example app starts and serves correctly."""

import pytest
import httpx
import sys
from pathlib import Path

# Ensure the example can be imported
ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class TestHelloWorldExample:
    @pytest.fixture()
    def hello_app(self):
        from examples.hello_world.app import app
        return app

    @pytest.fixture()
    async def client(self, hello_app):
        transport = httpx.ASGITransport(app=hello_app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
            yield c

    async def test_health(self, client):
        resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}

    async def test_config_returns_hello_branding(self, client):
        resp = await client.get("/config")
        data = resp.json()
        assert data["app_name"] == "Hello World Agent"
        assert data["brand_name"] == "Hello"

    async def test_config_has_quick_action(self, client):
        resp = await client.get("/config")
        actions = resp.json()["quick_actions"]
        assert len(actions) == 1
        assert actions[0]["title"] == "Say Hello"

    async def test_config_no_features_enabled(self, client):
        resp = await client.get("/config")
        assert resp.json()["features"] == {}

    async def test_skills_not_available(self, client):
        resp = await client.get("/skills")
        assert resp.status_code == 404

    async def test_scheduled_agents_not_available(self, client):
        resp = await client.get("/scheduled-agents")
        assert resp.status_code == 404
