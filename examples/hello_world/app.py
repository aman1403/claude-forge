"""Hello World — minimal agent framework example.

Demonstrates a working agent app in ~30 lines:
- No database required
- No scheduler
- One custom MCP tool (greet)
- One quick action

Run with:
    uvicorn examples.hello-world.app:app --port 8080
"""

import sys
from pathlib import Path

# Add repo root to path
ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from claude_agent_sdk import tool, create_sdk_mcp_server
from backend.framework import FrameworkConfig, Feature, create_app


# --- Define a custom tool ---

@tool("greet", "Greet someone by name.", {"name": str})
async def greet(args):
    name = args.get("name", "World")
    return {"content": [{"type": "text", "text": f"Hello, {name}! Welcome aboard."}]}


greet_feature = Feature(
    name="greet",
    mcp_server_factory=lambda **kwargs: create_sdk_mcp_server(
        "greet", tools=[greet]
    ),
    mcp_server_name="greet",
)


# --- Configure and create the app ---

config = FrameworkConfig(
    app_name="Hello World Agent",
    brand_name="Hello",
    description="A minimal agent framework example",
    system_prompt="You are a friendly assistant. Use the greet tool when someone asks to be greeted.",
    db_dsn=None,              # no database
    scheduler_enabled=False,  # no scheduler
    features=[],              # no built-in feature routes
    quick_actions=[
        {
            "title": "Say Hello",
            "description": "Greet the world",
            "prompt": "Greet me!",
            "icon": "wave",
        },
    ],
)

app = create_app(config, features=[greet_feature])
