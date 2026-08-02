"""Skills feature — artifact learning and reusable workflow templates."""

from pathlib import Path
from backend.framework.feature import Feature
from backend.mcp_tools.artifacts import create_artifact_tools

_SCHEMA = (Path(__file__).parent / "schema.sql").read_text()

skills_feature = Feature(
    name="skills",
    schema_sql=_SCHEMA,
    mcp_server_factory=create_artifact_tools,
    mcp_server_name="artifacts",
    sidebar_tab={"key": "skills", "label": "Skills", "icon": "star"},
)
