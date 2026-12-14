"""Parse Google Places opening-hours periods and answer "open now?".

The Places API (New) returns ``regularOpeningHours.periods``: a list of
``{"open": {"day": 0-6, "hour": h, "minute": m}, "close": {...}}`` entries,
where day 0 is Sunday. A period without a ``close`` means the place is
open 24 hours from ``open``. This module turns that into a small, testable
structure.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, time
from typing import Optional

DAY_NAMES = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]


@dataclass(frozen=True)
class Period:
    """One open interval. ``close_day``/``close_time`` are None for 24h opening."""

    open_day: int  # 0 = Sunday .. 6 = Saturday (Google convention)
    open_time: time
    close_day: Optional[int] = None
    close_time: Optional[time] = None

    def _minutes(self, day: int, t: time) -> int:
        return day * 24 * 60 + t.hour * 60 + t.minute

    def contains(self, day: int, t: time) -> bool:
        """Return True if (day, time) falls inside this period."""
        start = self._minutes(self.open_day, self.open_time)
        if self.close_day is None or self.close_time is None:
            end = start + 24 * 60  # open for 24 hours from the open point
        else:
            end = self._minutes(self.close_day, self.close_time)
        if end <= start:  # closes after midnight / wraps the week
            end += 7 * 24 * 60
        moment = self._minutes(day, t)
        if moment < start:
            moment += 7 * 24 * 60
        return start <= moment < end


@dataclass
class OpeningHours:
    """Parsed opening hours for one place."""

    periods: list[Period] = field(default_factory=list)

    def is_open(self, day: int, t: time) -> bool:
        """Return True if the place is open at the given Google day/time."""
        return any(p.contains(day, t) for p in self.periods)

    def summary(self) -> str:
        """Return a compact human-readable summary, one line per day."""
        if not self.periods:
            return "Opening hours unknown"
        lines: list[str] = []
        for day in range(7):
            day_periods = [p for p in self.periods if p.open_day == day]
            if not day_periods:
                lines.append(f"{DAY_NAMES[day]}: Closed")
                continue
            spans = []
            for p in day_periods:
                if p.close_time is None:
                    spans.append("Open 24 hours")
                else:
                    spans.append(
                        f"{p.open_time.strftime('%H:%M')}-{p.close_time.strftime('%H:%M')}"
                    )
            lines.append(f"{DAY_NAMES[day]}: {', '.join(spans)}")
        return "\n".join(lines)


def _parse_point(point: dict) -> tuple[int, time]:
    return int(point["day"]), time(int(point.get("hour", 0)), int(point.get("minute", 0)))


def parse_opening_hours(opening_hours: Optional[dict]) -> OpeningHours:
    """Parse a Places API ``regularOpeningHours`` object into OpeningHours.

    Accepts ``None`` or an object without ``periods`` and returns an empty
    OpeningHours (unknown hours) rather than raising.
    """
    if not opening_hours:
        return OpeningHours()
    periods: list[Period] = []
    for raw in opening_hours.get("periods", []):
        if "open" not in raw:
            continue
        open_day, open_time = _parse_point(raw["open"])
        if "close" in raw:
            close_day, close_time = _parse_point(raw["close"])
            periods.append(Period(open_day, open_time, close_day, close_time))
        else:
            periods.append(Period(open_day, open_time))
    return OpeningHours(periods=periods)


def is_open_at(hours: OpeningHours, moment: datetime) -> bool:
    """Return True if ``hours`` say the place is open at ``moment``.

    Converts Python's Monday=0 weekday to Google's Sunday=0 convention.
    The datetime is interpreted in the place's local time; callers should
    pass a timezone-aware datetime already converted to local time.
    """
    google_day = (moment.weekday() + 1) % 7
    return hours.is_open(google_day, moment.time())
