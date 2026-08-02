"""Framework test conftest — for testing create_app and feature modules."""

import pytest


def pytest_collection_modifyitems(items):
    for item in items:
        item.add_marker(pytest.mark.framework)
