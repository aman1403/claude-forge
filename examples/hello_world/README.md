# Hello World Example

The simplest possible agent framework app — ~30 lines of code.

## What It Does

- One custom MCP tool: `greet` — says hello by name
- No database required
- No scheduler
- One quick action on the welcome screen

## Run

```bash
# From the repo root
uvicorn examples.hello-world.app:app --port 8080

# Then open the frontend (it proxies to port 8080)
cd frontend && npm run dev -- -p 3001
```

## Code

```python
from claude_agent_sdk import tool, create_sdk_mcp_server
from backend.framework import FrameworkConfig, Feature, create_app

@tool("greet", "Greet someone by name.", {"name": str})
async def greet(args):
    name = args.get("name", "World")
    return {"content": [{"type": "text", "text": f"Hello, {name}!"}]}

greet_feature = Feature(
    name="greet",
    mcp_server_factory=lambda **kwargs: create_sdk_mcp_server("greet", tools=[greet]),
    mcp_server_name="greet",
)

config = FrameworkConfig(
    app_name="Hello World Agent",
    system_prompt="You are a friendly assistant. Use the greet tool when asked.",
    db_dsn=None,
    scheduler_enabled=False,
    features=[],
)

app = create_app(config, features=[greet_feature])
```

That's it. The framework handles SSE streaming, session management, the chat UI, and everything else.
