"""Tests for the /chat SSE streaming endpoint.

These tests mock the agent runner to avoid spawning real Claude subprocesses,
and instead verify the SSE protocol shape.
"""

import pytest
import json
from unittest.mock import patch
from uuid import uuid4

from claude_agent_sdk import AssistantMessage, TextBlock, ResultMessage


def _make_assistant_msg(text: str) -> AssistantMessage:
    """Create an AssistantMessage with required fields."""
    return AssistantMessage(content=[TextBlock(text=text)], model="test-model")


def _make_result_msg() -> ResultMessage:
    """Create a ResultMessage with required fields."""
    return ResultMessage(
        subtype="result",
        duration_ms=100,
        duration_api_ms=80,
        is_error=False,
        num_turns=1,
        session_id="test",
        result="done",
    )


@pytest.mark.api
class TestChatSSE:
    async def test_chat_returns_event_stream(self, client):
        """POST /chat should return text/event-stream content type."""
        with patch("backend.agent.run_agent") as mock_run:
            async def fake_agent(prompt, session_id):
                yield session_id, _make_assistant_msg("Hello!")
                yield session_id, _make_result_msg()

            mock_run.side_effect = fake_agent

            resp = await client.post(
                "/chat",
                json={"prompt": "hi", "session_id": str(uuid4())},
            )
            assert resp.status_code == 200
            assert "text/event-stream" in resp.headers.get("content-type", "")

    async def test_chat_stream_contains_start_and_done(self, client):
        """SSE stream should begin with a start event and end with [DONE]."""
        with patch("backend.agent.run_agent") as mock_run:
            async def fake_agent(prompt, session_id):
                yield session_id, _make_assistant_msg("Hi")
                yield session_id, _make_result_msg()

            mock_run.side_effect = fake_agent

            resp = await client.post(
                "/chat",
                json={"prompt": "test", "session_id": str(uuid4())},
            )
            body = resp.text
            lines = [l for l in body.split("\n") if l.startswith("data: ")]

            first_payload = json.loads(lines[0].removeprefix("data: "))
            assert first_payload["type"] == "start"

            assert lines[-1] == "data: [DONE]"

    async def test_chat_stream_contains_text_delta(self, client):
        """The stream should include text-delta events for assistant text."""
        with patch("backend.agent.run_agent") as mock_run:
            async def fake_agent(prompt, session_id):
                yield session_id, _make_assistant_msg("Response text")
                yield session_id, _make_result_msg()

            mock_run.side_effect = fake_agent

            resp = await client.post(
                "/chat",
                json={"prompt": "test", "session_id": str(uuid4())},
            )
            body = resp.text
            events = []
            for line in body.split("\n"):
                if line.startswith("data: ") and line != "data: [DONE]":
                    try:
                        events.append(json.loads(line.removeprefix("data: ")))
                    except json.JSONDecodeError:
                        pass

            types = [e.get("type") for e in events]
            assert "text-delta" in types

    async def test_chat_requires_prompt(self, client):
        """POST /chat without a prompt should still return 200 (empty prompt is valid)."""
        with patch("backend.agent.run_agent") as mock_run:
            async def fake_agent(prompt, session_id):
                yield session_id, _make_assistant_msg("ok")
                yield session_id, _make_result_msg()

            mock_run.side_effect = fake_agent

            resp = await client.post("/chat", json={})
            assert resp.status_code == 200
