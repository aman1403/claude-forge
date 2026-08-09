"""Claude Forge — default entry point.

Runs the hello-world example by default. Replace this with your own
app configuration, or use it as a starting template.

    uvicorn backend.main:app --reload --port 8080

Deployment env vars (all optional):
    FORGE_DEMO_MODE=1        Public-demo hardening: disables shell/file tools
                             and the custom-tool executor, rate-limits /chat.
    FORGE_MAX_CONCURRENT=2   Cap concurrent agent subprocesses (default 5).
    FORGE_CHAT_RATE_LIMIT=20 Max /chat requests per IP per hour in demo mode.
    FORGE_FEATURES=a,b,c     Override the enabled feature list (e.g. drop
                             DB-backed features on a host without Postgres).
"""

import os
import time
from collections import defaultdict, deque
from urllib.parse import quote

from backend.framework import FrameworkConfig, Feature, create_app
from backend.framework.app_factory import sse_event  # re-export for tests

# Built-in features
from backend.features.memory import memory_feature
from backend.features.skills import skills_feature
from backend.features.scheduled_agents import scheduled_agents_feature
from backend.features.custom_tools import custom_tools_feature
from backend.features.deck_generator import deck_generator_feature
from backend.features.integrations import integrations_feature
from backend.features.feedback import feedback_feature
from backend.features.audit import audit_feature
from backend.features.sessions import sessions_feature

from backend.config import RDS_HOST, RDS_PORT, RDS_DATABASE, RDS_USERNAME, RDS_PASSWORD


def _build_dsn() -> str | None:
    if not RDS_USERNAME:
        return None
    return (
        f"postgresql://{quote(RDS_USERNAME, safe='')}:{quote(RDS_PASSWORD, safe='')}"
        f"@{RDS_HOST}:{RDS_PORT}/{RDS_DATABASE}"
    )


_DSN = _build_dsn()
_DEMO_MODE = os.environ.get("FORGE_DEMO_MODE", "").lower() in ("1", "true", "yes")

_DEFAULT_FEATURES = [
    "sessions", "skills", "scheduled_agents", "custom_tools",
    "integrations", "feedback",
]

# FORGE_FEATURES trims the enabled set per deployment, e.g. a DB-less host
# would set FORGE_FEATURES=integrations,feedback.
_env_features = os.environ.get("FORGE_FEATURES", "")
_enabled = (
    [f.strip() for f in _env_features.split(",") if f.strip()]
    if _env_features
    else list(_DEFAULT_FEATURES)
)
if _DEMO_MODE and "custom_tools" in _enabled:
    # Custom tools execute agent-written Python — keep that off on a public host.
    _enabled.remove("custom_tools")

config = FrameworkConfig(
    app_name="Claude Forge",
    brand_name="Forge",
    description="AI agent framework powered by Claude",
    system_prompt=(
        "You are a helpful AI assistant powered by Claude Forge. "
        "You have access to memory, skills, scheduled agents, and custom tools. "
        "Use the tools available to you to help the user."
    ),
    firm_id="default",
    db_dsn=_DSN,
    scheduler_enabled=_DSN is not None,
    features=_enabled,
    disallowed_tools=(
        ["Bash", "Read", "Write", "Edit", "NotebookEdit", "Glob", "Grep", "WebFetch"]
        if _DEMO_MODE
        else []
    ),
    sidebar_tabs=[
        {"key": "chats", "label": "Chats", "icon": "chat"},
        {"key": "skills", "label": "Skills", "icon": "star"},
        {"key": "scheduled", "label": "Proactive Agents", "icon": "clock"},
        {"key": "tools", "label": "Custom Tools", "icon": "wrench"},
        {"key": "integrations", "label": "MCPs", "icon": "plug"},
    ],
    quick_actions=[
        {
            "title": "What can you do?",
            "description": "Learn about available capabilities",
            "prompt": "What tools and capabilities do you have? Give me a quick overview.",
            "icon": "search",
        },
        {
            "title": "Create a Skill",
            "description": "Define a reusable workflow",
            "prompt": "Help me create a new skill",
            "icon": "star",
        },
    ],
)

app = create_app(config, features=[
    sessions_feature,
    memory_feature,
    skills_feature,
    scheduled_agents_feature,
    custom_tools_feature,
    deck_generator_feature,
    integrations_feature,
    feedback_feature,
    audit_feature,
])


# ---------------------------------------------------------------------------
# Demo-mode rate limiting — protects a public deployment from token abuse.
# Sliding one-hour window per client IP, applied to /chat only.
# ---------------------------------------------------------------------------
if _DEMO_MODE:
    _RATE_LIMIT = int(os.environ.get("FORGE_CHAT_RATE_LIMIT", "20"))
    _WINDOW_S = 3600
    _hits: dict[str, deque] = defaultdict(deque)

    def _client_ip(request) -> str:
        fwd = request.headers.get("x-forwarded-for")
        if fwd:
            return fwd.split(",")[0].strip()
        return request.client.host if request.client else "unknown"

    @app.middleware("http")
    async def _chat_rate_limiter(request, call_next):
        if request.url.path == "/chat" and request.method == "POST":
            ip = _client_ip(request)
            now = time.monotonic()
            window = _hits[ip]
            while window and now - window[0] > _WINDOW_S:
                window.popleft()
            if len(window) >= _RATE_LIMIT:
                from fastapi.responses import JSONResponse
                return JSONResponse(
                    {"error": "Demo rate limit reached — try again later."},
                    status_code=429,
                )
            window.append(now)
        return await call_next(request)
