"""Contract test conftest — API shape and SSE protocol validation."""

import pytest


def pytest_collection_modifyitems(items):
    for item in items:
        item.add_marker(pytest.mark.contract)
