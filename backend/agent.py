"""Agent runner — session-scoped Claude Agent SDK client management.

Handles per-session concurrency, MCP tool composition from features,
system prompt augmentation, and hook registration.
"""

import asyncio
import json
import os
from uuid import uuid4

from claude_agent_sdk import (
    ClaudeSDKClient,
    ClaudeAgentOptions,
    HookMatcher,
    TaskStartedMessage,
    TaskNotificationMessage,
)
from backend.framework.config import FrameworkConfig
from backend.hooks.langfuse_hook import langfuse_post_tool_hook
from backend.hooks.audit_hook import audit_pre_tool_hook, audit_post_tool_hook

# Per-session concurrency: each session_id gets its own lock (serializes same-session
# requests to protect .jsonl files) while different sessions run in parallel.
# A global semaphore caps total concurrent subprocesses to avoid resource exhaustion.
# Overridable via env for small hosts (e.g. FORGE_MAX_CONCURRENT=2 on a 512MB dyno).
MAX_CONCURRENT = int(os.environ.get("FORGE_MAX_CONCURRENT", "5"))
_semaphore = asyncio.Semaphore(MAX_CONCURRENT)
_session_clients: dict[str, ClaudeSDKClient] = {}
_session_task_ids: dict[str, set[str]] = {}
_session_locks: dict[str, asyncio.Lock] = {}


def _get_session_lock(session_id: str) -> asyncio.Lock:
    """Get or create a per-session lock. Safe without await (no yield point)."""
    if session_id not in _session_locks:
        _session_locks[session_id] = asyncio.Lock()
    return _session_locks[session_id]


def _get_config() -> FrameworkConfig:
    """Get the app's FrameworkConfig, falling back to defaults."""
    try:
        from backend.main import config as _app_config
        return _app_config
    except Exception:
        return FrameworkConfig()


def _get_features() -> list:
    """Get the app's registered features."""
    try:
        from backend.main import app as _app
        return getattr(_app.state, "features", [])
    except Exception:
        return []


def _build_mcp_servers() -> dict:
    """Build MCP tool servers from registered features + external MCPs.

    Reads features from app state and calls each feature's mcp_server_factory.
    No hardcoded tool imports — everything comes from features.
    """
    cfg = _get_config()
    features = _get_features()
    servers = {}

    for feat in features:
        if feat.mcp_server_factory is not None:
            server_name = feat.mcp_server_name or feat.name
            try:
                server = feat.mcp_server_factory(firm_id=cfg.firm_id, deck_dir=cfg.deck_dir)
                servers[server_name] = server
            except TypeError:
                # Factory doesn't accept kwargs — call with just firm_id
                try:
                    server = feat.mcp_server_factory(firm_id=cfg.firm_id)
                    servers[server_name] = server
                except TypeError:
                    # Factory takes no args
                    servers[server_name] = feat.mcp_server_factory()

    # Also include any servers directly set in config.mcp_servers
    servers.update(cfg.mcp_servers)

    # External MCP: Gmail (only if credentials are configured)
    gmail_client_id = os.environ.get("GMAIL_CLIENT_ID")
    if gmail_client_id:
        servers["gmail"] = {
            "command": "npx",
            "args": ["@gongrzhe/server-gmail-autoauth-mcp"],
            "env": {
                "GMAIL_CLIENT_ID": gmail_client_id,
                "GMAIL_CLIENT_SECRET": os.environ.get("GMAIL_CLIENT_SECRET", ""),
            },
        }

    return servers


def _get_subagents() -> dict:
    """Get subagent definitions from config + features."""
    cfg = _get_config()
    features = _get_features()
    subagents = dict(cfg.subagents)
    for feat in features:
        if feat.subagents:
            subagents.update(feat.subagents)
    return subagents


async def _build_system_prompt() -> str:
    """Augment the base system prompt with learned preferences.

    Queries saved user preferences and feedback from memory and
    appends them so every response reflects learned preferences.
    """
    cfg = _get_config()
    base_prompt = cfg.system_prompt

    if not base_prompt:
        return ""

    try:
        from backend.mcp_tools._db import fetch
        rows = await fetch(
            "SELECT value FROM copilot_memory "
            "WHERE firm_id = $1 "
            "AND (memory_type = 'user_pref' OR key LIKE 'bespoke_preferences:%') "
            "ORDER BY updated_at DESC LIMIT 15",
            cfg.firm_id,
        )
        if not rows:
            return base_prompt

        pref_lines = []
        for r in rows:
            val = r["value"]
            if isinstance(val, dict):
                pref_lines.append(val.get("content", str(val)))
            elif isinstance(val, str):
                try:
                    parsed = json.loads(val)
                    pref_lines.append(parsed.get("content", val))
                except (json.JSONDecodeError, TypeError, AttributeError):
                    pref_lines.append(val)
            else:
                pref_lines.append(str(val))
        prefs = "\n".join(f"- {p}" for p in pref_lines if p)
        brand = cfg.brand_name
        return (
            f"{base_prompt}\n\n"
            f"## {brand} Preferences\n"
            f"Apply these learned preferences to all responses:\n{prefs}"
        )
    except Exception:
        return base_prompt


async def _get_options() -> ClaudeAgentOptions:
    cfg = _get_config()

    # Forward AWS credentials + config env vars to the CLI subprocess
    env = dict(cfg.env_vars)
    for key in ("AWS_PROFILE", "AWS_REGION", "AWS_ACCESS_KEY_ID",
                "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN"):
        val = os.environ.get(key)
        if val:
            env[key] = val

    system_prompt = await _build_system_prompt()

    return ClaudeAgentOptions(
        system_prompt=system_prompt,
        permission_mode=cfg.permission_mode,
        allowed_tools=list(cfg.allowed_tools),
        disallowed_tools=list(cfg.disallowed_tools),
        env=env,
        mcp_servers=_build_mcp_servers(),
        agents=_get_subagents(),
        hooks={
            "PreToolUse": [
                HookMatcher(matcher=".*", hooks=[audit_pre_tool_hook]),
            ],
            "PostToolUse": [
                HookMatcher(matcher=".*", hooks=[
                    langfuse_post_tool_hook,
                    audit_post_tool_hook,
                ]),
            ],
        },
    )


async def run_agent(prompt: str, session_id: str | None = None):
    """
    Run the agent. Yields messages as they arrive.

    Creates a fresh ClaudeSDKClient per request. The SDK client is one-shot
    by design — stdin is closed after receive_response() completes, so the
    client cannot be reused for subsequent queries.

    Concurrency model:
    - Different session_ids run in parallel (different .jsonl files).
    - Same session_id serializes via per-session lock (protects .jsonl).
    - Global semaphore caps total concurrent subprocesses.
    """
    sid = session_id or str(uuid4())
    lock = _get_session_lock(sid)

    async with lock:
        async with _semaphore:
            client = ClaudeSDKClient(options=await _get_options())
            _session_clients[sid] = client
            _session_task_ids[sid] = set()
            try:
                async with client:
                    await client.query(prompt, session_id=sid)
                    async for message in client.receive_response():
                        if isinstance(message, TaskStartedMessage):
                            _session_task_ids[sid].add(message.task_id)
                        elif isinstance(message, TaskNotificationMessage):
                            _session_task_ids[sid].discard(message.task_id)
                        yield sid, message
            finally:
                _session_clients.pop(sid, None)
                _session_task_ids.pop(sid, None)


async def cancel_agent(session_id: str | None = None):
    """Cancel a specific session, or all active sessions if session_id is None."""
    if session_id:
        client = _session_clients.get(session_id)
        if client is None:
            return
        for task_id in list(_session_task_ids.get(session_id, set())):
            try:
                await client.stop_task(task_id)
            except Exception:
                pass
        await client.interrupt()
    else:
        for sid in list(_session_clients.keys()):
            await cancel_agent(sid)
