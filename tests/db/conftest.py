"""DB test conftest — marker only (db_pool fixture is in root conftest)."""

import pytest


def pytest_collection_modifyitems(items):
    for item in items:
        item.add_marker(pytest.mark.db)
