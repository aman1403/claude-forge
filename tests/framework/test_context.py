"""Tests for RuntimeContext and ContextVar scoping."""

import asyncio
import pytest

from backend.framework.context import (
    RuntimeContext,
    set_context,
    get_context,
    get_firm_id,
)


class TestRuntimeContext:
    def test_default_firm_id(self):
        ctx = RuntimeContext()
        assert ctx.firm_id == "default"

    def test_custom_firm_id(self):
        ctx = RuntimeContext(firm_id="acme")
        assert ctx.firm_id == "acme"

    def test_request_id_auto_generated(self):
        ctx = RuntimeContext()
        assert ctx.request_id is not None
        assert len(ctx.request_id) > 0

    def test_two_contexts_have_different_request_ids(self):
        a = RuntimeContext()
        b = RuntimeContext()
        assert a.request_id != b.request_id


class TestContextVar:
    def test_get_firm_id_default_when_not_set(self):
        # In a fresh context, get_firm_id returns "default"
        assert get_firm_id() == "default"

    def test_set_and_get_context(self):
        ctx = RuntimeContext(firm_id="test-firm", session_id="s123")
        set_context(ctx)
        retrieved = get_context()
        assert retrieved is not None
        assert retrieved.firm_id == "test-firm"
        assert retrieved.session_id == "s123"

    def test_get_firm_id_after_set(self):
        set_context(RuntimeContext(firm_id="my-firm"))
        assert get_firm_id() == "my-firm"

    async def test_concurrent_contexts_isolated(self):
        """Different async tasks should have independent contexts."""
        results = {}

        async def task_a():
            set_context(RuntimeContext(firm_id="firm-a"))
            await asyncio.sleep(0.01)  # yield to let task_b run
            results["a"] = get_firm_id()

        async def task_b():
            set_context(RuntimeContext(firm_id="firm-b"))
            await asyncio.sleep(0.01)
            results["b"] = get_firm_id()

        await asyncio.gather(task_a(), task_b())
        assert results["a"] == "firm-a"
        assert results["b"] == "firm-b"
