"""Integrations feature — external MCP integration listing."""

from backend.framework.feature import Feature

integrations_feature = Feature(
    name="integrations",
    sidebar_tab={"key": "integrations", "label": "MCPs", "icon": "plug"},
)
