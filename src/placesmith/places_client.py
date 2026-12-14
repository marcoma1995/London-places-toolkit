"""Minimal client for the Google Places API (New).

Covers the two endpoints a directory-verification workflow needs:
Text Search (find candidates for a name) and Place Details (fetch the
canonical record for one place). Field masks keep responses — and
billing — limited to what the toolkit actually uses.

The API key is read from the ``GOOGLE_PLACES_API_KEY`` environment
variable unless passed explicitly. Never commit a key to source control.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Optional

import requests

BASE_URL = "https://places.googleapis.com/v1"

SEARCH_FIELD_MASK = (
    "places.id,places.displayName,places.formattedAddress,"
    "places.location,places.businessStatus,places.primaryType"
)
DETAILS_FIELD_MASK = (
    "id,displayName,formattedAddress,location,businessStatus,"
    "primaryType,rating,userRatingCount,regularOpeningHours,"
    "websiteUri,nationalPhoneNumber,googleMapsUri"
)


class PlacesError(RuntimeError):
    """Raised when the Places API returns an error or is unreachable."""


@dataclass
class Place:
    """A normalised subset of a Places API place record."""

    place_id: str
    name: str
    address: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    business_status: str = ""
    primary_type: str = ""
    rating: Optional[float] = None
    user_rating_count: Optional[int] = None
    opening_hours: Optional[dict] = None
    website: str = ""
    phone: str = ""
    maps_uri: str = ""

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> "Place":
        location = data.get("location") or {}
        display = data.get("displayName") or {}
        return cls(
            place_id=data.get("id", ""),
            name=display.get("text", ""),
            address=data.get("formattedAddress", ""),
            latitude=location.get("latitude"),
            longitude=location.get("longitude"),
            business_status=data.get("businessStatus", ""),
            primary_type=data.get("primaryType", ""),
            rating=data.get("rating"),
            user_rating_count=data.get("userRatingCount"),
            opening_hours=data.get("regularOpeningHours"),
            website=data.get("websiteUri", ""),
            phone=data.get("nationalPhoneNumber", ""),
            maps_uri=data.get("googleMapsUri", ""),
        )


class PlacesClient:
    """Client for Places API (New) text search and place details."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        session: Optional[requests.Session] = None,
        timeout: float = 15.0,
    ) -> None:
        self.api_key = api_key or os.environ.get("GOOGLE_PLACES_API_KEY", "")
        if not self.api_key:
            raise PlacesError(
                "No Google Places API key: pass api_key= or set GOOGLE_PLACES_API_KEY."
            )
        self.session = session or requests.Session()
        self.timeout = timeout

    def _headers(self, field_mask: str) -> dict[str, str]:
        return {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": self.api_key,
            "X-Goog-FieldMask": field_mask,
        }

    def _post(self, path: str, payload: dict, field_mask: str) -> dict:
        try:
            resp = self.session.post(
                f"{BASE_URL}{path}",
                json=payload,
                headers=self._headers(field_mask),
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise PlacesError(f"Places API request failed: {exc}") from exc
        return self._unwrap(resp)

    def _get(self, path: str, field_mask: str) -> dict:
        try:
            resp = self.session.get(
                f"{BASE_URL}{path}",
                headers=self._headers(field_mask),
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise PlacesError(f"Places API request failed: {exc}") from exc
        return self._unwrap(resp)

    @staticmethod
    def _unwrap(resp: requests.Response) -> dict:
        if resp.status_code >= 400:
            try:
                message = resp.json().get("error", {}).get("message", resp.text)
            except ValueError:
                message = resp.text
            raise PlacesError(f"Places API error {resp.status_code}: {message}")
        return resp.json()

    def text_search(
        self,
        query: str,
        *,
        max_results: int = 5,
        language_code: str = "en-GB",
        region_code: str = "GB",
    ) -> list[Place]:
        """Search for places matching a free-text query, best matches first."""
        payload = {
            "textQuery": query,
            "maxResultCount": max_results,
            "languageCode": language_code,
            "regionCode": region_code,
        }
        data = self._post("/places:searchText", payload, SEARCH_FIELD_MASK)
        return [Place.from_api(p) for p in data.get("places", [])]

    def place_details(self, place_id: str) -> Place:
        """Fetch the full record for one place by its Place ID."""
        if not place_id:
            raise PlacesError("place_id must not be empty")
        data = self._get(f"/places/{place_id}", DETAILS_FIELD_MASK)
        return Place.from_api(data)
