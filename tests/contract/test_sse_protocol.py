"""Contract tests for the SSE streaming protocol.

Validates that SSE events match the Vercel AI SDK UI Message Stream Protocol v1.
These tests use mock agent responses to verify the event shapes without
calling the Claude API.
"""

import pytest
import json
import httpx
from unittest.mock import patch
from uuid import uuid4

from claude_agent_sdk import AssistantMessage, TextBlock, ResultMessage


def _make_assistant_msg(text: str) -> AssistantMessage:
    return AssistantMessage(content=[TextBlock(text=text)], model="test")


def _make_result_msg() -> ResultMessage:
    return ResultMessage(
        subtype="result", duration_ms=100, duration_api_ms=80,
        is_error=False, num_turns=1, session_id="test", result="done",
    )


def _parse_sse_events(body: str) -> list[dict | str]:
    """Parse SSE body into list of JSON payloads or raw strings."""
    events = []
    for line in body.split("\n"):
        if line.startswith("data: "):
            payload = line.removeprefix("data: ")
            try:
                events.append(json.loads(payload))
            except json.JSONDecodeError:
                events.append(payload)
    return events


@pytest.fixture()
async def client(db_pool):
    from backend.main import app
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.contract
class TestSSEProtocol:
    async def test_stream_starts_with_start_event(self, client):
        with patch("backend.agent.run_agent") as mock:
            async def fake(prompt, session_id):
                yield session_id, _make_assistant_msg("hi")
                yield session_id, _make_result_msg()
            mock.side_effect = fake

            resp = await client.post("/chat", json={"prompt": "test", "session_id": str(uuid4())})
            events = _parse_sse_events(resp.text)
            assert isinstance(events[0], dict)
            assert events[0]["type"] == "start"
            assert "messageId" in events[0]

    async def test_stream_ends_with_done(self, client):
        with patch("backend.agent.run_agent") as mock:
            async def fake(prompt, session_id):
                yield session_id, _make_assistant_msg("hi")
                yield session_id, _make_result_msg()
            mock.side_effect = fake

            resp = await client.post("/chat", json={"prompt": "test", "session_id": str(uuid4())})
            events = _parse_sse_events(resp.text)
            assert events[-1] == "[DONE]"

    async def test_stream_contains_session_event(self, client):
        with patch("backend.agent.run_agent") as mock:
            async def fake(prompt, session_id):
                yield session_id, _make_assistant_msg("hi")
                yield session_id, _make_result_msg()
            mock.side_effect = fake

            resp = await client.post("/chat", json={"prompt": "test", "session_id": str(uuid4())})
            events = _parse_sse_events(resp.text)
            session_events = [e for e in events if isinstance(e, dict) and e.get("type") == "data-session"]
            assert len(session_events) == 1
            assert "session_id" in session_events[0]["data"]

    async def test_text_events_have_correct_shape(self, client):
        with patch("backend.agent.run_agent") as mock:
            async def fake(prompt, session_id):
                yield session_id, _make_assistant_msg("Hello world")
                yield session_id, _make_result_msg()
            mock.side_effect = fake

            resp = await client.post("/chat", json={"prompt": "test", "session_id": str(uuid4())})
            events = _parse_sse_events(resp.text)

            # Find text-start
            text_starts = [e for e in events if isinstance(e, dict) and e.get("type") == "text-start"]
            assert len(text_starts) >= 1
            assert "id" in text_starts[0]

            # Find text-delta
            text_deltas = [e for e in events if isinstance(e, dict) and e.get("type") == "text-delta"]
            assert len(text_deltas) >= 1
            assert "id" in text_deltas[0]
            assert "delta" in text_deltas[0]
            assert text_deltas[0]["delta"] == "Hello world"

    async def test_finish_event_present(self, client):
        with patch("backend.agent.run_agent") as mock:
            async def fake(prompt, session_id):
                yield session_id, _make_assistant_msg("done")
                yield session_id, _make_result_msg()
            mock.side_effect = fake

            resp = await client.post("/chat", json={"prompt": "test", "session_id": str(uuid4())})
            events = _parse_sse_events(resp.text)
            finish_events = [e for e in events if isinstance(e, dict) and e.get("type") == "finish"]
            assert len(finish_events) >= 1

    async def test_content_type_is_event_stream(self, client):
        with patch("backend.agent.run_agent") as mock:
            async def fake(prompt, session_id):
                yield session_id, _make_assistant_msg("ok")
                yield session_id, _make_result_msg()
            mock.side_effect = fake

            resp = await client.post("/chat", json={"prompt": "test", "session_id": str(uuid4())})
            assert "text/event-stream" in resp.headers["content-type"]

    async def test_vercel_ai_header_present(self, client):
        with patch("backend.agent.run_agent") as mock:
            async def fake(prompt, session_id):
                yield session_id, _make_assistant_msg("ok")
                yield session_id, _make_result_msg()
            mock.side_effect = fake

            resp = await client.post("/chat", json={"prompt": "test", "session_id": str(uuid4())})
            assert resp.headers.get("x-vercel-ai-ui-message-stream") == "v1"
