"""Scheduled agents feature — cron-based recurring agent runs."""

from pathlib import Path
from backend.framework.feature import Feature
from backend.mcp_tools.scheduled_agents import create_scheduled_agent_tools

_SCHEMA = (Path(__file__).parent / "schema.sql").read_text()

scheduled_agents_feature = Feature(
    name="scheduled_agents",
    schema_sql=_SCHEMA,
    mcp_server_factory=create_scheduled_agent_tools,
    mcp_server_name="scheduled-agents",
    sidebar_tab={"key": "scheduled", "label": "Proactive Agents", "icon": "clock"},
)
