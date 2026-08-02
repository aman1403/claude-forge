"""Tests for the audit hook helpers in backend/hooks/audit_hook.py."""

import time

from backend.hooks.audit_hook import _start_times, _prune_stale_start_times, _START_TIME_TTL_S


class TestPruneStaleStartTimes:
    def setup_method(self):
        _start_times.clear()

    def teardown_method(self):
        _start_times.clear()

    def test_removes_stale_entries(self):
        # Insert an entry that is older than the TTL
        _start_times["old-tool"] = time.monotonic() - _START_TIME_TTL_S - 10
        _start_times["fresh-tool"] = time.monotonic()

        _prune_stale_start_times()

        assert "old-tool" not in _start_times
        assert "fresh-tool" in _start_times

    def test_keeps_fresh_entries(self):
        _start_times["recent"] = time.monotonic() - 1  # 1 second ago
        _prune_stale_start_times()
        assert "recent" in _start_times

    def test_empty_dict_no_error(self):
        _prune_stale_start_times()  # should not raise

    def test_all_stale_clears_dict(self):
        _start_times["a"] = time.monotonic() - _START_TIME_TTL_S - 100
        _start_times["b"] = time.monotonic() - _START_TIME_TTL_S - 200
        _prune_stale_start_times()
        assert len(_start_times) == 0
