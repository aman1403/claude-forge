"""Tests for the FrameworkConfig dataclass."""

import pytest

from backend.framework.config import FrameworkConfig


class TestFrameworkConfigDefaults:
    def test_default_app_name(self):
        cfg = FrameworkConfig()
        assert cfg.app_name == "AI Agent"

    def test_default_brand_name(self):
        cfg = FrameworkConfig()
        assert cfg.brand_name == "Agent"

    def test_default_firm_id(self):
        cfg = FrameworkConfig()
        assert cfg.firm_id == "default"

    def test_default_db_dsn_is_none(self):
        cfg = FrameworkConfig()
        assert cfg.db_dsn is None

    def test_default_scheduler_enabled(self):
        cfg = FrameworkConfig()
        assert cfg.scheduler_enabled is True

    def test_default_langfuse_disabled(self):
        cfg = FrameworkConfig()
        assert cfg.langfuse_config is None

    def test_default_features_include_core(self):
        cfg = FrameworkConfig()
        assert "sessions" in cfg.features
        assert "skills" in cfg.features

    def test_default_cors_includes_localhost(self):
        cfg = FrameworkConfig()
        assert any("localhost" in o for o in cfg.cors_origins)


class TestFrameworkConfigOverrides:
    def test_custom_app_name(self):
        cfg = FrameworkConfig(app_name="My Agent")
        assert cfg.app_name == "My Agent"

    def test_custom_firm_id(self):
        cfg = FrameworkConfig(firm_id="acme-corp")
        assert cfg.firm_id == "acme-corp"

    def test_custom_db_dsn(self):
        cfg = FrameworkConfig(db_dsn="postgresql://user:pass@host:5432/db")
        assert cfg.db_dsn is not None
        assert "postgresql" in cfg.db_dsn

    def test_disable_scheduler(self):
        cfg = FrameworkConfig(scheduler_enabled=False)
        assert cfg.scheduler_enabled is False

    def test_empty_features(self):
        cfg = FrameworkConfig(features=[])
        assert cfg.features == []

    def test_custom_sidebar_tabs(self):
        tabs = [{"key": "chats", "label": "Chats", "icon": "chat"}]
        cfg = FrameworkConfig(sidebar_tabs=tabs)
        assert len(cfg.sidebar_tabs) == 1
        assert cfg.sidebar_tabs[0]["key"] == "chats"

    def test_custom_quick_actions(self):
        actions = [{"title": "Hello", "prompt": "Say hi", "description": "Greet", "icon": "wave"}]
        cfg = FrameworkConfig(quick_actions=actions)
        assert len(cfg.quick_actions) == 1
        assert cfg.quick_actions[0]["title"] == "Hello"
