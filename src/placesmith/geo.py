"""Great-circle distances and simple travel-time estimates."""

from __future__ import annotations

import math
from dataclasses import dataclass

EARTH_RADIUS_KM = 6371.0088
DEFAULT_WALK_SPEED_KMH = 5.0


@dataclass(frozen=True)
class Coordinates:
    """A latitude/longitude pair in decimal degrees."""

    latitude: float
    longitude: float

    def __post_init__(self) -> None:
        if not -90.0 <= self.latitude <= 90.0:
            raise ValueError(f"latitude out of range: {self.latitude}")
        if not -180.0 <= self.longitude <= 180.0:
            raise ValueError(f"longitude out of range: {self.longitude}")


def haversine_km(a: Coordinates, b: Coordinates) -> float:
    """Return the great-circle distance between two points, in kilometres."""
    lat1, lon1 = math.radians(a.latitude), math.radians(a.longitude)
    lat2, lon2 = math.radians(b.latitude), math.radians(b.longitude)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))


def walk_time_minutes(distance_km: float, speed_kmh: float = DEFAULT_WALK_SPEED_KMH) -> float:
    """Estimate walking time in minutes for a straight-line distance.

    Straight-line distance underestimates real walking routes; treat the
    result as a rough guide, not a routing answer.
    """
    if distance_km < 0:
        raise ValueError("distance_km must be non-negative")
    if speed_kmh <= 0:
        raise ValueError("speed_kmh must be positive")
    return distance_km / speed_kmh * 60.0


def format_distance(distance_km: float) -> str:
    """Format a distance for display, e.g. ``850 m`` or ``3.2 km``."""
    if distance_km < 0:
        raise ValueError("distance_km must be non-negative")
    if distance_km < 1.0:
        return f"{round(distance_km * 1000):.0f} m"
    return f"{distance_km:.1f} km"
