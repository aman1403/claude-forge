"""Tests for the SSE event formatter in backend/main.py."""

import json

from backend.main import sse_event


class TestSseEvent:
    def test_dict_input_returns_json_data_line(self):
        result = sse_event({"type": "start", "messageId": "abc"})
        assert result.startswith("data: ")
        assert result.endswith("\n\n")

    def test_dict_input_is_valid_json(self):
        result = sse_event({"type": "start", "messageId": "abc"})
        payload = result.removeprefix("data: ").rstrip("\n")
        parsed = json.loads(payload)
        assert parsed["type"] == "start"
        assert parsed["messageId"] == "abc"

    def test_string_input_returned_as_is(self):
        result = sse_event("[DONE]")
        assert result == "data: [DONE]\n\n"

    def test_empty_dict(self):
        result = sse_event({})
        payload = json.loads(result.removeprefix("data: ").rstrip("\n"))
        assert payload == {}

    def test_nested_dict(self):
        data = {"type": "data-session", "data": {"session_id": "s123"}}
        result = sse_event(data)
        parsed = json.loads(result.removeprefix("data: ").rstrip("\n"))
        assert parsed["data"]["session_id"] == "s123"

    def test_double_newline_terminator(self):
        """SSE spec requires each event ends with \\n\\n."""
        result = sse_event("hello")
        assert result[-2:] == "\n\n"
        assert result[-3] != "\n"  # not triple newline
