"""placesmith: verify and enrich local place lists with Google Places (New)."""

from placesmith.geo import format_distance, haversine_km, walk_time_minutes
from placesmith.hours import OpeningHours, is_open_at, parse_opening_hours
from placesmith.matcher import MatchResult, best_match, normalise

__version__ = "0.1.0"

__all__ = [
    "MatchResult",
    "OpeningHours",
    "__version__",
    "best_match",
    "format_distance",
    "haversine_km",
    "is_open_at",
    "normalise",
    "parse_opening_hours",
    "walk_time_minutes",
]
