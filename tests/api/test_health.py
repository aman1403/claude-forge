"""Tests for the /health endpoint."""

import pytest


@pytest.mark.api
class TestHealth:
    async def test_health_returns_200(self, client_no_db):
        resp = await client_no_db.get("/health")
        assert resp.status_code == 200

    async def test_health_returns_ok_status(self, client_no_db):
        resp = await client_no_db.get("/health")
        assert resp.json() == {"status": "ok"}
