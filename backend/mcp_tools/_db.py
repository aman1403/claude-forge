"""Shared database helpers — re-exports from backend.framework.db.

This file exists for backward compatibility. New code should import
from backend.framework.db directly.
"""

from backend.framework.db import fetch, execute, fetch_val, rows_to_text

__all__ = ["fetch", "execute", "fetch_val", "rows_to_text"]
