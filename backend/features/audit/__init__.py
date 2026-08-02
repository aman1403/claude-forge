"""Audit feature — tool call audit trail."""

from pathlib import Path
from backend.framework.feature import Feature

_SCHEMA = (Path(__file__).parent / "schema.sql").read_text()

audit_feature = Feature(
    name="audit",
    schema_sql=_SCHEMA,
)
