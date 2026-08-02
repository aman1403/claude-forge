"""API test conftest — httpx AsyncClient wrapping the FastAPI app.

Reuses the db_pool fixture from tests/db/conftest.py for database access.
API tests skip when no Postgres is available.
"""

import pytest
import httpx


@pytest.fixture()
async def client(db_pool):
    """Async HTTP client pointing at the FastAPI app.

    The db_pool fixture ensures the schema is applied and
    backend.db.connection._pool is monkeypatched.
    """
    from backend.main import app

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.fixture()
async def client_no_db():
    """Async HTTP client WITHOUT database — for endpoints that don't need it."""
    from backend.main import app

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


def pytest_collection_modifyitems(items):
    for item in items:
        item.add_marker(pytest.mark.api)
