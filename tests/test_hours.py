from datetime import datetime, time

from placesmith.hours import is_open_at, parse_opening_hours

# Google day convention: 0 = Sunday. Monday = 1, Friday = 5, Saturday = 6.
SAMPLE = {
    "periods": [
        # Monday 09:00-17:00
        {"open": {"day": 1, "hour": 9, "minute": 0}, "close": {"day": 1, "hour": 17, "minute": 0}},
        # Friday 09:00 to Saturday 02:00 (past midnight)
        {"open": {"day": 5, "hour": 9, "minute": 0}, "close": {"day": 6, "hour": 2, "minute": 0}},
        # Sunday: open 24 hours (no close)
        {"open": {"day": 0, "hour": 0, "minute": 0}},
    ]
}


def test_parse_and_open_during_hours():
    hours = parse_opening_hours(SAMPLE)
    assert hours.is_open(1, time(10, 0)) is True
    assert hours.is_open(1, time(18, 0)) is False
    assert hours.is_open(2, time(10, 0)) is False  # Tuesday closed


def test_past_midnight_period():
    hours = parse_opening_hours(SAMPLE)
    assert hours.is_open(6, time(1, 0)) is True   # Saturday 01:00, Friday session
    assert hours.is_open(6, time(3, 0)) is False


def test_open_24_hours():
    hours = parse_opening_hours(SAMPLE)
    assert hours.is_open(0, time(23, 59)) is True


def test_is_open_at_converts_weekday():
    hours = parse_opening_hours(SAMPLE)
    # 2026-12-14 is a Monday.
    assert is_open_at(hours, datetime(2026, 12, 14, 10, 0)) is True
    assert is_open_at(hours, datetime(2026, 12, 14, 20, 0)) is False


def test_empty_hours():
    hours = parse_opening_hours(None)
    assert hours.is_open(1, time(10, 0)) is False
    assert hours.summary() == "Opening hours unknown"


def test_summary_mentions_days():
    summary = parse_opening_hours(SAMPLE).summary()
    assert "Monday: 09:00-17:00" in summary
    assert "Tuesday: Closed" in summary
    assert "Sunday: Open 24 hours" in summary
