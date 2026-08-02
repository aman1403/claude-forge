"""App factory — create_app(config) builds a fully configured FastAPI application.

This is the framework's main entry point. It takes a FrameworkConfig and returns
a FastAPI app with all routes, MCP tools, hooks, and lifecycle management.
"""

import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from claude_agent_sdk import (
    ResultMessage,
    AssistantMessage,
    SystemMessage,
    UserMessage,
    TextBlock,
    ToolUseBlock,
    ToolResultBlock,
    TaskStartedMessage,
    TaskProgressMessage,
    TaskNotificationMessage,
    get_session_messages,
)

from backend.framework.config import FrameworkConfig
from backend.framework.feature import Feature

log = logging.getLogger(__name__)


def sse_event(data: dict | str) -> str:
    """Format a single SSE event."""
    if isinstance(data, str):
        return f"data: {data}\n\n"
    return f"data: {json.dumps(data)}\n\n"


def create_app(config: FrameworkConfig, features: list[Feature] | None = None) -> FastAPI:
    """Build a FastAPI application from the given configuration.

    This is the framework's primary API. All behavior is driven by config —
    database, scheduler, features, tools, branding, etc.

    Args:
        config: Framework configuration.
        features: Optional list of Feature modules to compose into the app.
                  Each feature can contribute schema, tools, routes, and sidebar tabs.
    """
    _features = features or []
    # -----------------------------------------------------------------------
    # State shared across routes (scoped to this app instance)
    # -----------------------------------------------------------------------
    _PROJECT_DIR = os.getcwd()
    _session_sdk_ids: dict[str, list[str]] = {}
    _session_labels: dict[str, str] = {}

    # -----------------------------------------------------------------------
    # SDK project dir helper
    # -----------------------------------------------------------------------
    try:
        from claude_agent_sdk._internal.sessions import (
            _find_project_dir,
            _canonicalize_path as _sdk_canonicalize,
        )

        def _get_sdk_project_dir():
            return _find_project_dir(_sdk_canonicalize(_PROJECT_DIR))
    except Exception:
        log.warning(
            "claude_agent_sdk._internal.sessions unavailable — "
            "session file persistence and listing will be disabled."
        )

        def _get_sdk_project_dir():
            return None

    # -----------------------------------------------------------------------
    # DB session helpers
    # -----------------------------------------------------------------------
    async def _load_sessions_from_db() -> None:
        try:
            from backend.mcp_tools._db import fetch
            rows = await fetch(
                "SELECT session_id, label, sdk_ids FROM copilot_chat_sessions "
                "WHERE firm_id = $1 ORDER BY updated_at DESC",
                config.firm_id,
            )
            for row in rows:
                sid = row["session_id"]
                _session_labels[sid] = row["label"]
                _session_sdk_ids[sid] = list(row["sdk_ids"] or [])
            log.info("Loaded %d sessions from DB", len(rows))
        except Exception:
            log.exception("Failed to load sessions from DB — starting with empty session list")

    async def _upsert_session_db(session_id: str) -> None:
        try:
            from backend.mcp_tools._db import execute
            label = _session_labels.get(session_id, "")
            sdk_ids = _session_sdk_ids.get(session_id, [])
            await execute(
                """
                INSERT INTO copilot_chat_sessions (session_id, firm_id, label, sdk_ids, updated_at)
                VALUES ($1, $2, $3, $4, now())
                ON CONFLICT (session_id) DO UPDATE
                    SET label = EXCLUDED.label,
                        sdk_ids = EXCLUDED.sdk_ids,
                        updated_at = now()
                """,
                session_id,
                config.firm_id,
                label,
                sdk_ids,
            )
        except Exception:
            log.exception("Failed to persist session %s to DB", session_id)

    async def _delete_session_db(session_id: str) -> None:
        try:
            from backend.mcp_tools._db import execute
            await execute(
                "DELETE FROM copilot_chat_sessions WHERE session_id = $1",
                session_id,
            )
        except Exception:
            log.exception("Failed to delete session %s from DB", session_id)

    def _persist_chat_messages(
        sdk_session_id: str, user_prompt: str, text_parts: list[str]
    ):
        try:
            project_dir = _get_sdk_project_dir()
            if project_dir is None:
                return

            session_file = project_dir / f"{sdk_session_id}.jsonl"
            if not session_file.is_file():
                return

            full_text = "".join(text_parts)

            last_lines = session_file.read_text(encoding="utf-8").strip().split("\n")
            parent_uuid = None
            for line in reversed(last_lines):
                try:
                    prev = json.loads(line)
                    if isinstance(prev.get("uuid"), str):
                        parent_uuid = prev["uuid"]
                        break
                except Exception:
                    continue

            entries: list[dict] = []

            if user_prompt.strip():
                user_uuid = str(uuid4())
                user_entry: dict = {
                    "type": "user",
                    "sessionId": sdk_session_id,
                    "message": {"role": "user", "content": user_prompt},
                    "uuid": user_uuid,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
                if parent_uuid:
                    user_entry["parentUuid"] = parent_uuid
                entries.append(user_entry)
                parent_uuid = user_uuid

            if full_text.strip():
                asst_entry: dict = {
                    "type": "assistant",
                    "sessionId": sdk_session_id,
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "text", "text": full_text}],
                    },
                    "uuid": str(uuid4()),
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
                if parent_uuid:
                    asst_entry["parentUuid"] = parent_uuid
                entries.append(asst_entry)

            if entries:
                with open(session_file, "a", encoding="utf-8") as f:
                    for entry in entries:
                        f.write(json.dumps(entry) + "\n")
        except Exception:
            log.exception("persist: failed")

    # -----------------------------------------------------------------------
    # Lifespan
    # -----------------------------------------------------------------------
    @asynccontextmanager
    async def lifespan(app):
        if config.db_dsn:
            from backend.db.connection import init_pool, close_pool
            await init_pool()

            # Apply feature schemas
            from backend.db.connection import get_pool
            pool = get_pool()
            if pool:
                async with pool.acquire() as conn:
                    for feat in _features:
                        if feat.schema_sql:
                            await conn.execute(feat.schema_sql)
                    # Run feature seed functions
                    for feat in _features:
                        if feat.seed_fn:
                            await feat.seed_fn(conn)

            await _load_sessions_from_db()

            if config.scheduler_enabled:
                from backend.scheduler import start_scheduler
                start_scheduler()

        # Run feature startup hooks
        for feat in _features:
            if feat.startup_fn:
                await feat.startup_fn()

        yield

        # Run feature shutdown hooks
        for feat in _features:
            if feat.shutdown_fn:
                await feat.shutdown_fn()

        if config.db_dsn:
            if config.scheduler_enabled:
                from backend.scheduler import stop_scheduler
                await stop_scheduler()
            from backend.db.connection import close_pool
            await close_pool()

    # -----------------------------------------------------------------------
    # Create the app
    # -----------------------------------------------------------------------
    app = FastAPI(title=config.app_name, lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Store config and features on app state
    app.state.config = config
    app.state.features = _features

    # Mount feature routers
    for feat in _features:
        if feat.router is not None:
            app.include_router(feat.router)

    # -----------------------------------------------------------------------
    # Core routes (always available)
    # -----------------------------------------------------------------------
    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.get("/config")
    async def get_config():
        """Return frontend configuration — branding, tabs, actions, features."""
        enabled = {f: True for f in config.features}
        # Aggregate sidebar tabs: config tabs + feature-contributed tabs
        all_tabs = list(config.sidebar_tabs)
        seen_keys = {t["key"] for t in all_tabs}
        for feat in _features:
            if feat.sidebar_tab and feat.sidebar_tab.get("key") not in seen_keys:
                all_tabs.append(feat.sidebar_tab)
                seen_keys.add(feat.sidebar_tab["key"])
        return {
            "app_name": config.app_name,
            "brand_name": config.brand_name,
            "description": config.description,
            "sidebar_tabs": all_tabs,
            "quick_actions": config.quick_actions,
            "features": enabled,
        }

    @app.post("/stop")
    async def stop(request: Request):
        from backend.agent import cancel_agent
        body = {}
        try:
            body = await request.json()
        except Exception:
            pass
        sid = body.get("session_id")
        await cancel_agent(sid)
        return {"status": "stopped"}

    @app.post("/chat")
    async def chat(request: Request):
        """Stream agent responses formatted for Vercel AI SDK UI Message Stream Protocol."""
        from backend.agent import run_agent, cancel_agent
        from backend.hooks import audit_hook
        from backend.framework.context import set_context, RuntimeContext

        body = await request.json()

        # Set per-request runtime context
        set_context(RuntimeContext(firm_id=config.firm_id))

        if "messages" in body:
            messages = body["messages"]
            prompt = messages[-1]["content"] if messages else ""
        else:
            prompt = body.get("prompt", "")

        session_id = body.get("session_id") or str(uuid4())

        async def event_stream():
            msg_id = str(uuid4())
            text_part_id = None
            has_started = False
            current_session_id = None
            pending_deck_tool_ids: set[str] = set()
            collected_text_parts: list[str] = []
            audit_hook.sdk_session_id_var.set(None)

            try:
                async for sid, message in run_agent(prompt, session_id):
                    if await request.is_disconnected():
                        await cancel_agent(session_id)
                        return

                    if not has_started:
                        current_session_id = sid
                        if sid not in _session_labels:
                            _session_labels[sid] = prompt
                        yield sse_event({"type": "start", "messageId": msg_id})
                        yield sse_event({
                            "type": "data-session",
                            "data": {"session_id": sid},
                        })
                        has_started = True

                    if isinstance(message, TaskStartedMessage):
                        yield sse_event({
                            "type": "data-task",
                            "data": {
                                "event": "started",
                                "taskId": message.task_id,
                                "description": message.description,
                                "toolUseId": message.tool_use_id or "",
                            },
                        })

                    elif isinstance(message, TaskProgressMessage):
                        yield sse_event({
                            "type": "data-task",
                            "data": {
                                "event": "progress",
                                "taskId": message.task_id,
                                "description": message.description,
                                "lastToolName": message.last_tool_name or "",
                            },
                        })

                    elif isinstance(message, TaskNotificationMessage):
                        yield sse_event({
                            "type": "data-task",
                            "data": {
                                "event": "done",
                                "taskId": message.task_id,
                                "status": message.status,
                                "summary": message.summary[:2000] if message.summary else "",
                            },
                        })

                    elif isinstance(message, SystemMessage):
                        if message.data and "session_id" in message.data:
                            audit_hook.sdk_session_id_var.set(message.data["session_id"])

                    elif isinstance(message, AssistantMessage):
                        if hasattr(message, "content"):
                            for block in message.content:
                                if isinstance(block, TextBlock):
                                    if text_part_id is None:
                                        text_part_id = str(uuid4())
                                        yield sse_event({"type": "text-start", "id": text_part_id})

                                    collected_text_parts.append(block.text)
                                    yield sse_event({
                                        "type": "text-delta",
                                        "id": text_part_id,
                                        "delta": block.text,
                                    })

                                elif isinstance(block, ToolUseBlock) or (hasattr(block, "name") and hasattr(block, "input")):
                                    tool_call_id = getattr(block, "id", str(uuid4()))
                                    tool_name = getattr(block, "name", "unknown")
                                    tool_input = getattr(block, "input", {})

                                    if text_part_id is not None:
                                        yield sse_event({"type": "text-end", "id": text_part_id})
                                        text_part_id = None

                                    if isinstance(tool_input, str):
                                        try:
                                            import ast
                                            tool_input = ast.literal_eval(tool_input)
                                        except Exception:
                                            tool_input = {"raw": tool_input}

                                    if tool_name == "mcp__deck-gen__generate_deck":
                                        pending_deck_tool_ids.add(tool_call_id)

                                    yield sse_event({
                                        "type": "tool-input-start",
                                        "toolCallId": tool_call_id,
                                        "toolName": tool_name,
                                    })
                                    yield sse_event({
                                        "type": "tool-input-available",
                                        "toolCallId": tool_call_id,
                                        "toolName": tool_name,
                                        "input": tool_input if isinstance(tool_input, dict) else {},
                                    })

                    elif isinstance(message, UserMessage):
                        if hasattr(message, "content"):
                            for block in message.content:
                                if isinstance(block, ToolResultBlock):
                                    tool_use_id = getattr(block, "tool_use_id", "")
                                    content = getattr(block, "content", "")

                                    if isinstance(content, list):
                                        content = "\n".join(
                                            b.get("text", "") if isinstance(b, dict) else str(b)
                                            for b in content
                                        )

                                    if tool_use_id in pending_deck_tool_ids:
                                        pending_deck_tool_ids.discard(tool_use_id)
                                        if isinstance(content, str) and "File: " in content:
                                            file_path = content.split("File: ")[-1].strip()
                                            try:
                                                with open(file_path, "r") as f:
                                                    deck_html = f.read()
                                                yield sse_event({
                                                    "type": "data-deck",
                                                    "data": {"html": deck_html},
                                                })
                                            except Exception:
                                                pass

                                    if isinstance(content, str) and len(content) > 2000:
                                        content = content[:2000] + "\n... (truncated)"
                                    yield sse_event({
                                        "type": "tool-output-available",
                                        "toolCallId": tool_use_id,
                                        "output": content,
                                    })

                    elif isinstance(message, ResultMessage):
                        if text_part_id is not None:
                            yield sse_event({"type": "text-end", "id": text_part_id})
                            text_part_id = None

            except asyncio.CancelledError:
                if has_started:
                    await cancel_agent(session_id)
                yield sse_event({"type": "finish"})
                yield "data: [DONE]\n\n"
                return

            sdk_sid = audit_hook.sdk_session_id_var.get()
            if sdk_sid and current_session_id:
                _session_sdk_ids.setdefault(current_session_id, [])
                if sdk_sid not in _session_sdk_ids[current_session_id]:
                    _session_sdk_ids[current_session_id].append(sdk_sid)
                asyncio.create_task(_upsert_session_db(current_session_id))

            if sdk_sid:
                _persist_chat_messages(sdk_sid, prompt, collected_text_parts)

            if not has_started:
                yield sse_event({"type": "start", "messageId": msg_id})

            yield sse_event({"type": "finish"})
            yield "data: [DONE]\n\n"

        return StreamingResponse(
            event_stream(),
            media_type="text/event-stream",
            headers={
                "x-vercel-ai-ui-message-stream": "v1",
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            },
        )

    # -----------------------------------------------------------------------
    # Session routes
    # -----------------------------------------------------------------------
    @app.get("/sessions")
    async def sessions_list():
        results = []
        for sid, label in _session_labels.items():
            sdk_ids = _session_sdk_ids.get(sid, [])
            last_modified = 0
            try:
                project_dir = _get_sdk_project_dir()
                if project_dir:
                    for sdk_id in reversed(sdk_ids):
                        f = project_dir / f"{sdk_id}.jsonl"
                        if f.is_file():
                            last_modified = int(f.stat().st_mtime * 1000)
                            break
            except Exception:
                pass
            results.append({
                "session_id": sid,
                "summary": label,
                "first_prompt": label,
                "last_modified": last_modified or 0,
                "cwd": _PROJECT_DIR,
            })
        results.sort(key=lambda r: r["last_modified"], reverse=True)
        return results

    @app.get("/sessions/{session_id}/messages")
    async def session_messages(session_id: str):
        try:
            sdk_ids = _session_sdk_ids.get(session_id)
            if sdk_ids:
                all_messages = []
                for sdk_id in sdk_ids:
                    msgs = get_session_messages(session_id=sdk_id, directory=_PROJECT_DIR)
                    all_messages.extend(msgs)
                return all_messages
            return get_session_messages(session_id=session_id, directory=_PROJECT_DIR)
        except Exception:
            return []

    @app.delete("/sessions/{session_id}")
    async def delete_session(session_id: str):
        project_dir = _get_sdk_project_dir()
        if project_dir is None:
            return {"status": "not_found"}
        _session_labels.pop(session_id, None)
        sdk_ids = _session_sdk_ids.pop(session_id, [session_id])
        deleted = 0
        for sdk_id in sdk_ids:
            session_file = project_dir / f"{sdk_id}.jsonl"
            if session_file.is_file():
                session_file.unlink()
                deleted += 1
        await _delete_session_db(session_id)
        return {"status": "deleted" if deleted else "not_found"}

    # -----------------------------------------------------------------------
    # Feature routes — only registered if feature is enabled
    # -----------------------------------------------------------------------
    if "skills" in config.features:
        @app.get("/skills")
        async def skills_list():
            try:
                from backend.mcp_tools._db import fetch
                rows = await fetch(
                    "SELECT name, artifact_type, description FROM copilot_skills "
                    "WHERE firm_id = $1 ORDER BY name",
                    config.firm_id,
                )
                return [dict(r) for r in rows]
            except Exception:
                return []

    if "scheduled_agents" in config.features:
        from backend.scheduler import (
            run_scheduled_agent, is_running as is_agent_running,
            _safe_run,
        )

        @app.get("/scheduled-agents")
        async def scheduled_agents_list():
            try:
                from backend.mcp_tools._db import fetch
                rows = await fetch(
                    """
                    SELECT a.id, a.name, a.description, a.cron, a.enabled,
                           a.last_run_at, a.next_run_at,
                           r.status as last_status, r.duration_ms as last_duration
                    FROM copilot_scheduled_agents a
                    LEFT JOIN LATERAL (
                        SELECT status, duration_ms
                        FROM copilot_scheduled_runs
                        WHERE agent_id = a.id
                        ORDER BY started_at DESC LIMIT 1
                    ) r ON true
                    WHERE a.firm_id = $1
                    ORDER BY a.name
                    """,
                    config.firm_id,
                )
                result = []
                for r in rows:
                    item = dict(r)
                    for key in ("last_run_at", "next_run_at"):
                        if item.get(key):
                            item[key] = item[key].isoformat()
                    item["running"] = is_agent_running(item["id"])
                    result.append(item)
                return result
            except Exception:
                return []

        @app.post("/scheduled-agents/{agent_id}/run")
        async def scheduled_agent_run(agent_id: int):
            if is_agent_running(agent_id):
                return {"status": "already_running"}
            asyncio.create_task(_safe_run(agent_id))
            return {"status": "started"}

        @app.get("/scheduled-agents/{agent_id}/runs")
        async def scheduled_agent_runs(agent_id: int):
            try:
                from backend.mcp_tools._db import fetch
                rows = await fetch(
                    """
                    SELECT id, status, result, session_id, started_at, finished_at, duration_ms
                    FROM copilot_scheduled_runs
                    WHERE agent_id = $1
                    ORDER BY started_at DESC LIMIT 10
                    """,
                    agent_id,
                )
                result = []
                for r in rows:
                    item = dict(r)
                    for key in ("started_at", "finished_at"):
                        if item.get(key):
                            item[key] = item[key].isoformat()
                    if item.get("result") and len(item["result"]) > 200:
                        item["result"] = item["result"][:200] + "..."
                    result.append(item)
                return result
            except Exception:
                return []

        @app.get("/scheduled-runs/{run_id}/result")
        async def scheduled_run_result(run_id: int):
            try:
                from backend.mcp_tools._db import fetch
                rows = await fetch(
                    "SELECT id, status, result, started_at, finished_at, duration_ms "
                    "FROM copilot_scheduled_runs WHERE id = $1",
                    run_id,
                )
                if not rows:
                    return {"error": "not found"}
                item = dict(rows[0])
                for key in ("started_at", "finished_at"):
                    if item.get(key):
                        item[key] = item[key].isoformat()
                return item
            except Exception:
                return {"error": "failed"}

        @app.patch("/scheduled-agents/{agent_id}")
        async def scheduled_agent_update(agent_id: int, request: Request):
            from croniter import croniter
            from backend.mcp_tools._db import execute
            from backend.mcp_tools.scheduled_agents import _validate_cron

            body = await request.json()

            ALLOWED = {"enabled", "cron", "description", "prompt"}
            unknown = set(body) - ALLOWED
            if unknown:
                return JSONResponse(status_code=422, content={"error": f"Unknown fields: {', '.join(sorted(unknown))}"})

            if "enabled" in body and not isinstance(body["enabled"], bool):
                return JSONResponse(status_code=422, content={"error": "'enabled' must be a boolean"})

            if "cron" in body:
                if not isinstance(body["cron"], str) or len(body["cron"]) > 100:
                    return JSONResponse(status_code=422, content={"error": "'cron' must be a string <= 100 characters"})
                err = _validate_cron(body["cron"])
                if err:
                    return JSONResponse(status_code=422, content={"error": f"Invalid cron expression: {err}"})

            for field in ("description", "prompt"):
                if field in body:
                    if not isinstance(body[field], str):
                        return JSONResponse(status_code=422, content={"error": f"'{field}' must be a string"})
                    if len(body[field]) > 10_000:
                        return JSONResponse(status_code=422, content={"error": f"'{field}' must be <= 10000 characters"})

            sets = []
            params = []
            idx = 0

            for field in ("enabled", "cron", "description", "prompt"):
                if field in body:
                    idx += 1
                    sets.append(f"{field} = ${idx}")
                    params.append(body[field])

            if not sets:
                return {"status": "no_changes"}

            sets.append("updated_at = now()")
            idx += 1
            sql = f"UPDATE copilot_scheduled_agents SET {', '.join(sets)} WHERE id = ${idx}"
            params.append(agent_id)
            await execute(sql, *params)

            if "cron" in body:
                nxt = croniter(body["cron"], datetime.now().astimezone()).get_next(datetime)
                await execute(
                    "UPDATE copilot_scheduled_agents SET next_run_at = $1 WHERE id = $2",
                    nxt, agent_id,
                )

            return {"status": "updated"}

        @app.delete("/scheduled-agents/{agent_id}")
        async def scheduled_agent_delete(agent_id: int):
            from backend.mcp_tools._db import execute
            tag = await execute(
                "DELETE FROM copilot_scheduled_agents WHERE id = $1", agent_id
            )
            return {"status": "deleted" if tag == "DELETE 1" else "not_found"}

    if "custom_tools" in config.features:
        @app.get("/custom-tools")
        async def custom_tools_list():
            try:
                from backend.mcp_tools._db import fetch
                rows = await fetch(
                    "SELECT name, description, parameters, created_at "
                    "FROM copilot_custom_tools WHERE firm_id = $1 ORDER BY name",
                    config.firm_id,
                )
                return [dict(r) for r in rows]
            except Exception:
                return []

    if "integrations" in config.features:
        @app.get("/integrations")
        async def integrations_list():
            from pathlib import Path
            from backend.agent import _build_mcp_servers

            registered = set(_build_mcp_servers().keys())

            gmail_authed = (
                "gmail" in registered
                and Path.home().joinpath(".gmail-mcp", "credentials.json").is_file()
            )

            available = [
                {
                    "name": "Gmail",
                    "key": "gmail",
                    "description": "Search, read, draft, and send emails",
                    "connected": gmail_authed,
                },
                {
                    "name": "Slack",
                    "key": "slack",
                    "description": "Post messages, search channels, read threads",
                    "connected": "slack" in registered,
                },
                {
                    "name": "Google Calendar",
                    "key": "calendar",
                    "description": "View and create meetings, check availability",
                    "connected": "calendar" in registered,
                },
                {
                    "name": "Jira",
                    "key": "jira",
                    "description": "Create issues, search tasks, track projects",
                    "connected": "jira" in registered,
                },
            ]
            return available

    if "feedback" in config.features:
        @app.post("/feedback")
        async def feedback_endpoint(request: Request):
            body = await request.json()
            rating = body.get("rating")
            comment = body.get("comment", "")
            session_id = body.get("session_id", "")
            message_id = body.get("message_id", "")

            saved = False
            if config.langfuse_config:
                try:
                    from backend.hooks.langfuse_hook import langfuse
                    langfuse.create_score(
                        name="user_feedback",
                        value=1.0 if rating == "up" else 0.0,
                        comment=comment,
                        data_type="NUMERIC",
                        metadata={
                            "session_id": session_id,
                            "message_id": message_id,
                            "rating": rating,
                        },
                    )
                    saved = True
                except Exception:
                    pass

            return {"status": "recorded" if saved else "partial", "langfuse": saved}

    return app
