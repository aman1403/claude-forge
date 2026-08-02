"""Tests for session CRUD endpoints."""

import pytest


@pytest.mark.api
class TestSessionsAPI:
    async def test_list_sessions_returns_list(self, client):
        resp = await client.get("/sessions")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    async def test_delete_nonexistent_session(self, client):
        resp = await client.delete("/sessions/nonexistent-session-id")
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] in ("deleted", "not_found")

    async def test_get_messages_for_nonexistent_session(self, client):
        resp = await client.get("/sessions/nonexistent-session-id/messages")
        assert resp.status_code == 200
        assert resp.json() == []
