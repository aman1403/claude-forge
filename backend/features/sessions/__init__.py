"""Sessions feature — chat session persistence."""

from pathlib import Path
from backend.framework.feature import Feature

_SCHEMA = (Path(__file__).parent / "schema.sql").read_text()

sessions_feature = Feature(
    name="sessions",
    schema_sql=_SCHEMA,
    sidebar_tab={"key": "chats", "label": "Chats", "icon": "chat"},
)
