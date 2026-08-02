"""Langfuse observability hook — logs every tool call as a trace/span.

Uses Langfuse v4 API (OpenTelemetry-based).
Initialized only when LANGFUSE_SECRET_KEY is set in environment.
"""

import logging
import os

# Suppress noisy OTel export failures when Langfuse is unreachable (no VPN)
logging.getLogger("opentelemetry.sdk.trace.export").setLevel(logging.CRITICAL)

langfuse = None

# Only initialize Langfuse if credentials are provided via environment
_secret_key = os.getenv("LANGFUSE_SECRET_KEY")
if _secret_key:
    try:
        from langfuse import Langfuse

        langfuse = Langfuse(
            secret_key=_secret_key,
            public_key=os.getenv("LANGFUSE_PUBLIC_KEY", ""),
            host=os.getenv("LANGFUSE_HOST", ""),
        )
    except Exception:
        logging.getLogger(__name__).warning("Failed to initialize Langfuse — observability disabled")


async def langfuse_post_tool_hook(input_data, tool_use_id, context):
    """Log every tool call to Langfuse for observability.

    No-op if Langfuse is not configured.
    """
    if langfuse is None:
        return {}

    tool_name = input_data.get("tool_name", "unknown")
    tool_input = input_data.get("tool_input", {})
    tool_response = input_data.get("tool_response")
    session_id = input_data.get("session_id", "")

    output = str(tool_response)[:2000] if tool_response else None

    try:
        span = langfuse.start_observation(
            name=tool_name,
            as_type="tool",
            input=tool_input,
            output=output,
            metadata={
                "tool_use_id": tool_use_id or input_data.get("tool_use_id"),
                "session_id": session_id,
                "agent_id": input_data.get("agent_id"),
                "agent_type": input_data.get("agent_type"),
            },
        )
        span.end()
    except Exception:
        pass  # Langfuse unreachable — don't block the agent

    return {}
