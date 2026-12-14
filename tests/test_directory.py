from placesmith.directory import NEEDS_REVIEW, NOT_FOUND, VERIFIED, verify_entry
from placesmith.geo import Coordinates
from placesmith.places_client import Place


class FakeClient:
    """In-memory stand-in for PlacesClient; no network involved."""

    def __init__(self, results):
        self._results = results

    def text_search(self, query, **kwargs):
        return self._results

    def place_details(self, place_id):
        return self._results[0]


def _place(**overrides):
    base = dict(
        place_id="abc123",
        name="Ramen Bar Soho",
        address="1 Example Street, London",
        latitude=51.5136,
        longitude=-0.1365,
        business_status="OPERATIONAL",
    )
    base.update(overrides)
    return Place(**base)


def test_verified_match():
    record = verify_entry("Ramen Bar Soho", FakeClient([_place()]))
    assert record.status == VERIFIED
    assert record.place_id == "abc123"


def test_not_found_when_no_candidates():
    record = verify_entry("Nowhere", FakeClient([]))
    assert record.status == NOT_FOUND


def test_closed_business_needs_review():
    record = verify_entry(
        "Ramen Bar Soho", FakeClient([_place(business_status="CLOSED_PERMANENTLY")])
    )
    assert record.status == NEEDS_REVIEW


def test_distance_columns_filled_with_reference():
    record = verify_entry(
        "Ramen Bar Soho",
        FakeClient([_place()]),
        reference=Coordinates(51.5074, -0.1278),
    )
    assert record.distance.endswith("km") or record.distance.endswith("m")
    assert record.walk_minutes is not None and record.walk_minutes > 0
