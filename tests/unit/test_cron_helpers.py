"""Tests for cron validation and scheduling helpers."""

from datetime import datetime

from backend.mcp_tools.scheduled_agents import _validate_cron
from backend.scheduler import _next_fire


class TestValidateCron:
    def test_valid_every_minute(self):
        assert _validate_cron("* * * * *") is None

    def test_valid_weekday_8am(self):
        assert _validate_cron("0 8 * * 1-5") is None

    def test_valid_every_6_hours(self):
        assert _validate_cron("0 */6 * * *") is None

    def test_valid_monday_9am(self):
        assert _validate_cron("0 9 * * 1") is None

    def test_invalid_expression_returns_error(self):
        result = _validate_cron("not a cron")
        assert result is not None
        assert isinstance(result, str)

    def test_invalid_too_few_fields(self):
        result = _validate_cron("* *")
        assert result is not None

    def test_invalid_out_of_range(self):
        result = _validate_cron("99 99 99 99 99")
        assert result is not None


class TestNextFire:
    def test_returns_datetime(self):
        result = _next_fire("* * * * *")
        assert isinstance(result, datetime)

    def test_next_fire_is_in_future(self):
        result = _next_fire("* * * * *")
        assert result > datetime.now().astimezone()

    def test_daily_8am(self):
        result = _next_fire("0 8 * * *")
        assert result.minute == 0
        assert result.hour == 8
