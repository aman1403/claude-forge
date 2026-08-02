"""Claude Forge — default entry point.

Runs the hello-world example by default. Replace this with your own
app configuration, or use it as a starting template.

    uvicorn backend.main:app --reload --port 8080
"""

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
    db_dsn=_build_dsn(),
    features=[
        "sessions",
        "skills",
        "scheduled_agents",
        "custom_tools",
        "integrations",
        "feedback",
    ],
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
