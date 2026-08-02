"""Custom tools feature — agent-created reusable Python functions."""

from pathlib import Path
from backend.framework.feature import Feature
from backend.mcp_tools.tool_creator import create_tool_creator_tools

_SCHEMA = (Path(__file__).parent / "schema.sql").read_text()

custom_tools_feature = Feature(
    name="custom_tools",
    schema_sql=_SCHEMA,
    mcp_server_factory=create_tool_creator_tools,
    mcp_server_name="tool-creator",
    sidebar_tab={"key": "tools", "label": "Custom Tools", "icon": "wrench"},
)
