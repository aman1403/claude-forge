"""Custom tool creator MCP tools — agent can save and run reusable Python functions.

The agent writes Python code that defines a `run(args)` function returning a string.
Code is saved to copilot_custom_tools and executed in a restricted namespace with
pandas, numpy, math, json, and datetime available.
"""

import json

from claude_agent_sdk import tool, create_sdk_mcp_server

from backend.mcp_tools._db import fetch as _fetch, execute as _execute

FIRM_ID = "default"  # Legacy default; use create_tool_creator_tools(firm_id=...) to override

# Allowed modules in the execution sandbox
_SAFE_MODULES = {
    "numpy": __import__("numpy"),
    "np": __import__("numpy"),
    "pandas": __import__("pandas"),
    "pd": __import__("pandas"),
    "math": __import__("math"),
    "json": __import__("json"),
    "datetime": __import__("datetime"),
}


def _text(msg: str) -> dict:
    return {"content": [{"type": "text", "text": msg}]}


@tool(
    "create_custom_tool",
    "Save a reusable Python function as a custom tool. The code MUST define a "
    "`run(args)` function that accepts a dict and returns a string result.\n\n"
    "Available libraries: numpy (np), pandas (pd), math, json, datetime, and any installed package.\n"
    "Execution runs in a separate subprocess with a 30-second timeout.\n\n"
    "Example code:\n"
    "```\n"
    "def run(args):\n"
    "    import numpy as np\n"
    "    returns = np.array(args['returns'])\n"
    "    sharpe = np.mean(returns) / np.std(returns) * np.sqrt(252)\n"
    "    return f'Sharpe ratio: {sharpe:.3f}'\n"
    "```\n\n"
    "Parameters should be a JSON array of parameter names the tool expects, "
    "e.g. [\"returns\", \"risk_free_rate\"].",
    {
        "name": str,
        "description": str,
        "code": str,
        "parameters": str,
    },
)
async def create_custom_tool(args: dict) -> dict:
    name = args["name"]
    description = args["description"]
    code = args["code"]

    # Parse parameters
    params_raw = args.get("parameters", "[]")
    if isinstance(params_raw, list):
        parameters = params_raw
    elif isinstance(params_raw, str):
        try:
            parameters = json.loads(params_raw)
        except (json.JSONDecodeError, TypeError):
            parameters = []
    else:
        parameters = []

    # Validate: code must define run(args)
    if "def run(" not in code:
        return _text("Error: code must define a `run(args)` function.")

    # Test compile
    try:
        compile(code, f"<custom_tool:{name}>", "exec")
    except SyntaxError as e:
        return _text(f"Error: syntax error in code: {e}")

    await _execute(
        "INSERT INTO copilot_custom_tools (firm_id, name, description, code, parameters) "
        "VALUES ($1, $2, $3, $4, $5) "
        "ON CONFLICT (firm_id, name) DO UPDATE SET "
        "description = $3, code = $4, parameters = $5, created_at = now()",
        FIRM_ID, name, description, code, json.dumps(parameters),
    )

    return _text(f"Custom tool '{name}' saved. Use run_custom_tool to execute it.")


@tool(
    "run_custom_tool",
    "Execute a previously saved custom tool by name. Pass arguments as a JSON string.\n\n"
    "Example: run_custom_tool(name='risk_adjusted_metrics', arguments='{\"returns\": [0.01, -0.02, 0.03]}')",
    {
        "name": str,
        "arguments": str,
    },
)
async def run_custom_tool(args: dict) -> dict:
    name = args["name"]

    # Load tool from DB
    rows = await _fetch(
        "SELECT code FROM copilot_custom_tools WHERE firm_id = $1 AND name = $2",
        FIRM_ID, name,
    )
    if not rows:
        return _text(f"Error: custom tool '{name}' not found. Use list_custom_tools to see available tools.")

    code = rows[0]["code"]

    # Parse arguments
    args_raw = args.get("arguments", "{}")
    if isinstance(args_raw, dict):
        tool_args = args_raw
    elif isinstance(args_raw, str):
        try:
            tool_args = json.loads(args_raw)
        except (json.JSONDecodeError, TypeError):
            tool_args = {}
    else:
        tool_args = {}

    # Execute in a subprocess with timeout.
    # The subprocess boundary is the isolation layer: it can be killed on timeout,
    # and a crash/OOM doesn't affect the main server process.
    import sys
    import tempfile
    import os

    # Check sandbox mode from framework config
    sandbox_mode = "restricted_imports"  # default
    try:
        from backend.framework.context import get_context
        ctx = get_context()
        if ctx:
            from backend.main import config as _app_config
            sandbox_mode = _app_config.tool_creator_sandbox
    except Exception:
        pass

    # Build import restriction preamble for restricted_imports mode
    _PRE_IMPORTS = ""
    _IMPORT_GUARD = ""
    if sandbox_mode == "restricted_imports":
        # Pre-import allowed packages (they may transitively import os, etc.)
        _PRE_IMPORTS = (
            "import math, datetime, collections, itertools, functools, decimal, statistics, re\n"
            "try:\n"
            "    import numpy, numpy as np\n"
            "except ImportError:\n"
            "    pass\n"
            "try:\n"
            "    import pandas, pandas as pd\n"
            "except ImportError:\n"
            "    pass\n"
            "\n"
        )
        # Install the guard AFTER pre-imports so their transitive deps are loaded
        _IMPORT_GUARD = (
            "import builtins as _builtins\n"
            "_ALLOWED = {'json', 'sys', 'math', 'datetime', 'time', 'numpy', 'np', 'pandas', 'pd', 'collections', 'itertools', 'functools', 'decimal', 'statistics', 're', 'builtins', 'numbers', 'operator', 'typing', 'types', 'abc', 'enum', 'warnings', 'contextlib', 'io', 'copy', 'struct', 'string', 'textwrap', 'bisect', 'heapq', 'array'}\n"
            "_original_import = _builtins.__import__\n"
            "def _restricted_import(name, *args, **kwargs):\n"
            "    top = name.split('.')[0]\n"
            "    if top not in _ALLOWED and not top.startswith('_'):\n"
            "        raise ImportError(f'Import of {name!r} is not allowed in restricted sandbox mode. Allowed: {sorted(_ALLOWED)}')\n"
            "    return _original_import(name, *args, **kwargs)\n"
            "_builtins.__import__ = _restricted_import\n"
            "\n"
        )

    runner_code = (
        "import json, sys\n"
        "\n"
        f"{_PRE_IMPORTS}"
        f"{_IMPORT_GUARD}"
        "tool_args = json.loads(sys.argv[1])\n"
        "\n"
        f"{code}\n"
        "\n"
        "if 'run' not in dir():\n"
        "    print('Error: tool code does not define a run function.', file=sys.stderr)\n"
        "    sys.exit(1)\n"
        "result = run(tool_args)\n"
        "print(result)\n"
    )

    runner_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write(runner_code)
            runner_path = f.name

        import asyncio
        proc = await asyncio.create_subprocess_exec(
            sys.executable, runner_path, json.dumps(tool_args),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30)
        except asyncio.TimeoutError:
            proc.kill()
            return _text(f"Error: tool '{name}' timed out after 30 seconds.")

        if proc.returncode != 0:
            err = stderr.decode().strip()
            return _text(f"Error executing tool '{name}': {err}")

        return _text(stdout.decode().strip())
    except Exception as e:
        return _text(f"Error executing tool '{name}': {type(e).__name__}: {e}")
    finally:
        if runner_path:
            try:
                os.unlink(runner_path)
            except OSError:
                pass


@tool(
    "list_custom_tools",
    "List all saved custom tools with their names and descriptions.",
    {},
)
async def list_custom_tools(args: dict) -> dict:
    rows = await _fetch(
        "SELECT name, description, parameters FROM copilot_custom_tools "
        "WHERE firm_id = $1 ORDER BY name",
        FIRM_ID,
    )
    if not rows:
        return _text("No custom tools saved yet.")

    lines = []
    for r in rows:
        params = r.get("parameters", [])
        if isinstance(params, str):
            try:
                params = json.loads(params)
            except Exception:
                params = []
        param_str = f" ({', '.join(params)})" if params else ""
        lines.append(f"- **{r['name']}**{param_str}: {r['description']}")

    return _text(f"Custom tools ({len(rows)}):\n\n" + "\n".join(lines))


@tool(
    "get_custom_tool",
    "Get the full definition of a custom tool, including its code.",
    {"name": str},
)
async def get_custom_tool(args: dict) -> dict:
    name = args["name"]
    rows = await _fetch(
        "SELECT name, description, code, parameters, created_at "
        "FROM copilot_custom_tools WHERE firm_id = $1 AND name = $2",
        FIRM_ID, name,
    )
    if not rows:
        return _text(f"Custom tool '{name}' not found.")

    r = rows[0]
    return _text(
        f"**{r['name']}**\n"
        f"Description: {r['description']}\n"
        f"Parameters: {r['parameters']}\n"
        f"Created: {r['created_at']}\n\n"
        f"```python\n{r['code']}\n```"
    )


def create_tool_creator_tools(firm_id: str = "default"):
    """Create an SDK MCP server with custom tool creator tools."""
    global FIRM_ID
    FIRM_ID = firm_id
    return create_sdk_mcp_server(
        "tool-creator",
        tools=[create_custom_tool, run_custom_tool, list_custom_tools, get_custom_tool],
    )
