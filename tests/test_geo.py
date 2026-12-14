import pytest

from placesmith.geo import Coordinates, format_distance, haversine_km, walk_time_minutes

CHARING_CROSS = Coordinates(51.5074, -0.1278)
GREENWICH = Coordinates(51.4779, -0.0015)


def test_haversine_zero_for_same_point():
    assert haversine_km(CHARING_CROSS, CHARING_CROSS) == 0.0


def test_haversine_known_distance():
    # Charing Cross to Greenwich Observatory is roughly 9 km straight-line.
    assert 8.0 < haversine_km(CHARING_CROSS, GREENWICH) < 10.0


def test_coordinates_validation():
    with pytest.raises(ValueError):
        Coordinates(91.0, 0.0)
    with pytest.raises(ValueError):
        Coordinates(0.0, 181.0)


def test_walk_time_minutes():
    assert walk_time_minutes(5.0) == pytest.approx(60.0)
    assert walk_time_minutes(1.0, speed_kmh=6.0) == pytest.approx(10.0)
    with pytest.raises(ValueError):
        walk_time_minutes(-1.0)


def test_format_distance():
    assert format_distance(0.85) == "850 m"
    assert format_distance(3.24) == "3.2 km"
    assert format_distance(0.0) == "0 m"
