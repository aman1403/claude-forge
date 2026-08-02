"""Memory feature — long-term key-value memory with full-text search.

Provides save_memory, recall_memory, list_memories, delete_memory MCP tools.
Backed by the copilot_memory table.
"""

from pathlib import Path

from backend.framework.feature import Feature
from backend.mcp_tools.memory import create_memory_tools

_SCHEMA = (Path(__file__).parent / "schema.sql").read_text()


def _make_memory_feature() -> Feature:
    return Feature(
        name="memory",
        schema_sql=_SCHEMA,
        mcp_server_factory=create_memory_tools,
        mcp_server_name="memory",
    )


memory_feature = _make_memory_feature()
