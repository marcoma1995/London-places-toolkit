"""Build a verified directory by merging a local list with Places data.

Each local entry is searched, the best candidate is fuzzy-matched, and
the merged record is flagged:

- ``verified``     — a confident match on an operating place
- ``needs_review`` — a candidate exists but the match is weak or the
                     business status is not OPERATIONAL
- ``not_found``    — no candidate returned at all

Records are plain dicts so they drop straight into CSV or Excel writers.
"""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Optional, Protocol, Sequence

from placesmith.geo import Coordinates, format_distance, haversine_km, walk_time_minutes
from placesmith.hours import parse_opening_hours
from placesmith.matcher import DEFAULT_THRESHOLD, similarity
from placesmith.places_client import Place

VERIFIED = "verified"
NEEDS_REVIEW = "needs_review"
NOT_FOUND = "not_found"


class Searcher(Protocol):
    """Anything that can search places and fetch details (PlacesClient fits)."""

    def text_search(self, query: str, **kwargs) -> list[Place]: ...

    def place_details(self, place_id: str) -> Place: ...


@dataclass
class DirectoryRecord:
    """One row of the verified directory."""

    local_name: str
    status: str
    matched_name: str = ""
    match_score: float = 0.0
    place_id: str = ""
    address: str = ""
    business_status: str = ""
    primary_type: str = ""
    rating: Optional[float] = None
    user_rating_count: Optional[int] = None
    opening_hours: str = ""
    distance: str = ""
    walk_minutes: Optional[int] = None
    website: str = ""
    phone: str = ""
    maps_uri: str = ""
    notes: str = ""

    def as_row(self) -> dict:
        return asdict(self)


def verify_entry(
    local_name: str,
    client: Searcher,
    *,
    query_suffix: str = "",
    threshold: float = DEFAULT_THRESHOLD,
    reference: Optional[Coordinates] = None,
    fetch_details: bool = True,
) -> DirectoryRecord:
    """Verify one local entry against Google Places."""
    query = f"{local_name} {query_suffix}".strip()
    candidates = client.text_search(query)
    if not candidates:
        return DirectoryRecord(local_name=local_name, status=NOT_FOUND, notes="No candidates returned")

    scored = sorted(
        ((similarity(local_name, c.name), c) for c in candidates),
        key=lambda pair: pair[0],
        reverse=True,
    )
    score, best = scored[0]

    place = best
    if fetch_details and best.place_id:
        place = client.place_details(best.place_id)

    record = DirectoryRecord(
        local_name=local_name,
        status=NEEDS_REVIEW,
        matched_name=place.name,
        match_score=round(score, 1),
        place_id=place.place_id,
        address=place.address,
        business_status=place.business_status,
        primary_type=place.primary_type,
        rating=place.rating,
        user_rating_count=place.user_rating_count,
        opening_hours=parse_opening_hours(place.opening_hours).summary().replace("\n", "; "),
        website=place.website,
        phone=place.phone,
        maps_uri=place.maps_uri,
    )

    if reference is not None and place.latitude is not None and place.longitude is not None:
        km = haversine_km(reference, Coordinates(place.latitude, place.longitude))
        record.distance = format_distance(km)
        record.walk_minutes = round(walk_time_minutes(km))

    if score >= threshold and place.business_status in ("", "OPERATIONAL"):
        record.status = VERIFIED
    elif score < threshold:
        record.notes = f"Match score {record.match_score} below threshold {threshold}"
    else:
        record.notes = f"Business status: {place.business_status}"
    return record


def build_directory(
    local_names: Iterable[str],
    client: Searcher,
    **kwargs,
) -> list[DirectoryRecord]:
    """Verify every local entry, preserving input order."""
    return [verify_entry(name, client, **kwargs) for name in local_names]


def write_csv(records: Sequence[DirectoryRecord], path: str | Path) -> Path:
    """Write directory records to a CSV file (Excel-friendly)."""
    path = Path(path)
    rows = [r.as_row() for r in records]
    fieldnames = list(rows[0].keys()) if rows else list(DirectoryRecord("", "").as_row().keys())
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path


def read_names_csv(path: str | Path, column: str = "name") -> list[str]:
    """Read local entry names from a CSV file's ``column`` (default ``name``)."""
    with Path(path).open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None or column not in reader.fieldnames:
            raise ValueError(f"CSV must contain a '{column}' column; found {reader.fieldnames}")
        return [row[column].strip() for row in reader if row[column].strip()]
