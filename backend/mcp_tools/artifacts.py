"""Artifact learning MCP tools — learn document styles and save them as reusable skills.

When a user shares a document (IC memo, meeting prep, research report), the agent
reads it, extracts the structure/style, and saves it as a skill. Future requests
for the same artifact type use the saved skill as a template.

Backed by copilot_skills table. Each skill stores:
  - name: unique identifier (e.g. 'ic_memo', 'meeting_prep')
  - artifact_type: category (memo, deck, report, brief)
  - style_profile: JSONB with sections, tone, formatting rules, data expectations
"""

import json

from claude_agent_sdk import tool, create_sdk_mcp_server

from backend.mcp_tools._db import fetch as _fetch, execute as _execute

FIRM_ID = "default"  # Legacy default; use create_artifact_tools(firm_id=...) to override


def _text(msg: str) -> dict:
    return {"content": [{"type": "text", "text": msg}]}


@tool(
    "learn_skill",
    "Analyze a document to learn its structure and style, then save as a reusable skill. "
    "Call this AFTER you have already read the document content. "
    "Pass the extracted style_profile as a JSON string with these fields: "
    "sections (ordered list of section names), "
    "tone (e.g. formal, analytical, conversational), "
    "formatting (bullet points vs prose, table usage, header levels), "
    "data_expectations (what metrics/data each section needs), "
    "length_guidance (page count or word count target), "
    "example_phrases (representative phrases that capture the tone). "
    "artifact_type is one of: memo, deck, report, brief, letter.",
    {
        "name": str,
        "artifact_type": str,
        "description": str,
        "style_profile": str,
    },
)
async def learn_skill(args):
    name = args["name"]
    artifact_type = args["artifact_type"]
    description = args["description"]
    raw_profile = args["style_profile"]

    try:
        profile = json.loads(raw_profile)
    except json.JSONDecodeError:
        profile = {"raw": raw_profile}

    await _execute(
        """
        INSERT INTO copilot_skills (firm_id, name, artifact_type, description, style_profile, updated_at)
        VALUES ($1, $2, $3, $4, $5, now())
        ON CONFLICT (firm_id, name)
        DO UPDATE SET artifact_type = $3, description = $4, style_profile = $5, updated_at = now()
        """,
        FIRM_ID,
        name,
        artifact_type,
        description,
        json.dumps(profile),
    )
    return _text(f"Skill saved: {name} ({artifact_type})")


@tool(
    "get_skill",
    "Retrieve a saved skill by name. Returns the full style profile so you can "
    "replicate the document structure and tone. "
    "Use list_skills first if you do not know the exact name.",
    {"name": str},
)
async def get_skill(args):
    name = args["name"]
    rows = await _fetch(
        """
        SELECT name, artifact_type, description, style_profile, updated_at
        FROM copilot_skills
        WHERE firm_id = $1 AND name = $2
        """,
        FIRM_ID,
        name,
    )

    if not rows:
        return _text(f"No skill found with name: {name}")

    skill = rows[0]
    profile = json.loads(skill["style_profile"]) if isinstance(skill["style_profile"], str) else skill["style_profile"]
    formatted = json.dumps(profile, indent=2)
    return _text(
        f"Skill: {skill['name']} ({skill['artifact_type']})\n"
        f"Description: {skill['description']}\n"
        f"Updated: {skill['updated_at']}\n\n"
        f"Style profile:\n```json\n{formatted}\n```"
    )


@tool(
    "list_skills",
    "List all saved skills, optionally filtered by artifact_type "
    "(memo, deck, report, brief, letter). Pass empty string to list all.",
    {"artifact_type": str},
)
async def list_skills(args):
    artifact_type = args.get("artifact_type", "")

    if artifact_type:
        rows = await _fetch(
            """
            SELECT name, artifact_type, description, updated_at
            FROM copilot_skills
            WHERE firm_id = $1 AND artifact_type = $2
            ORDER BY name
            """,
            FIRM_ID,
            artifact_type,
        )
    else:
        rows = await _fetch(
            """
            SELECT name, artifact_type, description, updated_at
            FROM copilot_skills
            WHERE firm_id = $1
            ORDER BY name
            """,
            FIRM_ID,
        )

    if not rows:
        return _text("No skills saved yet.")

    lines = [f"- **{r['name']}** ({r['artifact_type']}): {r['description']}" for r in rows]
    return _text(f"Saved skills ({len(rows)}):\n\n" + "\n".join(lines))


@tool(
    "delete_skill",
    "Delete a saved skill by exact name. Use list_skills first to find the name.",
    {"name": str},
)
async def delete_skill(args):
    name = args["name"]
    tag = await _execute(
        "DELETE FROM copilot_skills WHERE firm_id = $1 AND name = $2",
        FIRM_ID,
        name,
    )
    if tag == "DELETE 1":
        return _text(f"Deleted skill: {name}")
    return _text(f"No skill found with name: {name}")


@tool(
    "create_skill",
    "Create a reusable workflow skill with parameters. The agent translates "
    "a user's natural language description into a structured skill definition. "
    "parameters is a JSON array of parameter names (e.g. [\"client_ref\", \"ticker\"]). "
    "prompt is the workflow template using {{param}} placeholders. "
    "hints is an optional JSON array of execution suggestions. "
    "artifact_type defaults to 'workflow'.",
    {
        "name": str,
        "description": str,
        "parameters": str,
        "prompt": str,
        "hints": str,
        "artifact_type": str,
    },
)
async def create_skill(args):
    name = args["name"]
    description = args.get("description", "")
    artifact_type = args.get("artifact_type", "workflow")

    try:
        parameters = json.loads(args.get("parameters", "[]"))
    except json.JSONDecodeError:
        parameters = []

    prompt = args.get("prompt", "")

    try:
        hints = json.loads(args.get("hints", "[]"))
    except json.JSONDecodeError:
        hints = []

    # Preserve existing style_profile if this skill was previously learned from a document
    existing = await _fetch(
        "SELECT style_profile FROM copilot_skills WHERE firm_id = $1 AND name = $2",
        FIRM_ID, name,
    )
    existing_style = "{}"
    if existing and existing[0].get("style_profile"):
        sp = existing[0]["style_profile"]
        existing_style = sp if isinstance(sp, str) else json.dumps(sp)

    await _execute(
        """
        INSERT INTO copilot_skills (firm_id, name, artifact_type, description,
                                    style_profile, parameters, prompt, hints, updated_at)
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8, now())
        ON CONFLICT (firm_id, name)
        DO UPDATE SET description = $4, parameters = $6, prompt = $7,
                      hints = $8, artifact_type = $3, updated_at = now()
        """,
        FIRM_ID,
        name,
        artifact_type,
        description,
        existing_style,
        json.dumps(parameters),
        prompt,
        json.dumps(hints),
    )

    param_str = ", ".join(parameters) if parameters else "none"
    return _text(
        f"Skill created: **{name}**\n"
        f"Parameters: {param_str}\n"
        f"Run with: \"Run the {name} skill\" + parameter values"
    )


@tool(
    "run_skill",
    "Execute a saved skill by filling in its parameters. "
    "Pass the skill name and a JSON object mapping parameter names to values. "
    "Example: name='Quarterly Review', params='{\"client_ref\": \"marcus_chen\"}'. "
    "Returns a fully rendered prompt — execute it autonomously using your tools and subagents.",
    {"name": str, "params": str},
)
async def run_skill(args):
    name = args["name"]

    try:
        params = json.loads(args.get("params", "{}"))
    except json.JSONDecodeError:
        params = {}

    rows = await _fetch(
        """
        SELECT name, artifact_type, description, style_profile,
               parameters, prompt, hints
        FROM copilot_skills
        WHERE firm_id = $1 AND name = $2
        """,
        FIRM_ID,
        name,
    )

    if not rows:
        return _text(f"No skill found: {name}. Use list_skills to see available skills.")

    skill = rows[0]
    prompt = skill.get("prompt") or ""
    style_profile = skill.get("style_profile")
    hints = skill.get("hints") or []
    expected_params = skill.get("parameters") or []

    if not prompt:
        # Style-only skill (learned from document) — return style for reference
        profile_str = json.dumps(style_profile, indent=2) if style_profile else "none"
        return _text(
            f"Skill '{name}' is a style profile (no workflow prompt).\n"
            f"Style:\n```json\n{profile_str}\n```\n\n"
            f"Use this style when producing a {skill.get('artifact_type', 'document')}."
        )

    # Fill {{param}} placeholders
    rendered = prompt
    for key, value in params.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", str(value))

    # Check for unfilled parameters
    missing = [p for p in expected_params if f"{{{{{p}}}}}" in rendered]
    if missing:
        return _text(
            f"Missing parameters: {', '.join(missing)}\n"
            f"Expected: {json.dumps(expected_params)}\n"
            f"Provided: {json.dumps(params)}"
        )

    # Append style profile if present
    if style_profile and style_profile != {}:
        profile_str = json.dumps(style_profile, indent=2)
        rendered += f"\n\n---\nApply this style profile:\n```json\n{profile_str}\n```"

    # Append hints if present
    if hints and isinstance(hints, list) and len(hints) > 0:
        hint_lines = "\n".join(f"  {i+1}. {h}" for i, h in enumerate(hints))
        rendered += f"\n\n---\nSuggested approach:\n{hint_lines}"

    return _text(rendered)


def create_artifact_tools(firm_id: str = "default"):
    """Create an SDK MCP server with artifact learning + skills engine tools."""
    global FIRM_ID
    FIRM_ID = firm_id
    return create_sdk_mcp_server(
        "artifacts",
        tools=[learn_skill, get_skill, list_skills, delete_skill,
               create_skill, run_skill],
    )
