# Feature Guide

Features are the framework's plugin system. Each Feature is a self-contained module that can contribute tools, routes, schema, lifecycle hooks, and sidebar tabs to the app.

## Built-in Features

| Feature | Tools | Schema | Routes | Sidebar Tab |
|---------|-------|--------|--------|-------------|
| `memory` | save/recall/list/delete_memory | `copilot_memory` | - | - |
| `skills` | learn/create/run/get/list/delete_skill | `copilot_skills` | `GET /skills` | Skills |
| `scheduled_agents` | CRUD for scheduled agents + runs | 2 tables | CRUD endpoints | Proactive Agents |
| `custom_tools` | create/run/list/get_custom_tool | `copilot_custom_tools` | `GET /custom-tools` | Custom Tools |
| `deck_generator` | generate_deck | - | - | - |
| `integrations` | - | - | `GET /integrations` | MCPs |
| `feedback` | - | - | `POST /feedback` | - |
| `audit` | - | `copilot_audit_log` | - | - |
| `sessions` | - | `copilot_chat_sessions` | CRUD endpoints | Chats |

## Creating a Custom Feature

### 1. Define your tool

```python
from claude_agent_sdk import tool, create_sdk_mcp_server

@tool("my_tool", "Does something useful.", {"input": str})
async def my_tool(args):
    result = process(args["input"])
    return {"content": [{"type": "text", "text": result}]}
```

### 2. Create the Feature

```python
from backend.framework.feature import Feature

my_feature = Feature(
    name="my_feature",
    mcp_server_factory=lambda **kwargs: create_sdk_mcp_server(
        "my-tools", tools=[my_tool]
    ),
    mcp_server_name="my-tools",
    sidebar_tab={"key": "my-tab", "label": "My Feature", "icon": "star"},
)
```

### 3. Register with create_app

```python
app = create_app(config, features=[my_feature])
```

## Feature with Database

```python
from pathlib import Path

my_feature = Feature(
    name="my_feature",
    schema_sql=Path("schema.sql").read_text(),    # CREATE TABLE IF NOT EXISTS ...
    seed_fn=my_seed_function,                      # async (conn) -> None
    mcp_server_factory=create_my_tools,
    mcp_server_name="my-tools",
)
```

## Feature with Routes

```python
from fastapi import APIRouter

router = APIRouter()

@router.get("/my-data")
async def get_my_data():
    return {"data": []}

my_feature = Feature(
    name="my_feature",
    router=router,
)
```

## Feature with Lifecycle Hooks

```python
my_feature = Feature(
    name="my_feature",
    startup_fn=start_background_task,    # async () -> None
    shutdown_fn=stop_background_task,    # async () -> None
)
```

## Feature Composition

Features are composed at startup:
1. Schemas are applied in order
2. Seed functions run after schemas
3. MCP servers are merged into the agent's tool registry
4. Routers are mounted on the FastAPI app
5. Sidebar tabs are aggregated into the `/config` response
6. Startup hooks are called
7. On shutdown, shutdown hooks are called in reverse
