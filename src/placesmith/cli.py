"""Command-line interface: ``placesmith search|verify|distances``."""

from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

from placesmith.directory import build_directory, read_names_csv, write_csv
from placesmith.geo import Coordinates, format_distance, haversine_km, walk_time_minutes
from placesmith.places_client import PlacesClient, PlacesError


def _parse_latlon(text: str) -> Coordinates:
    try:
        lat_s, lon_s = text.split(",", 1)
        return Coordinates(float(lat_s), float(lon_s))
    except (ValueError, AttributeError) as exc:
        raise argparse.ArgumentTypeError(
            f"expected 'lat,lon' (e.g. 51.5074,-0.1278), got {text!r}"
        ) from exc


def _cmd_search(args: argparse.Namespace) -> int:
    client = PlacesClient()
    places = client.text_search(args.query, max_results=args.max_results)
    if not places:
        print("No places found.")
        return 0
    for place in places:
        print(f"{place.name} — {place.address} [{place.place_id}]")
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    client = PlacesClient()
    names = read_names_csv(args.input, column=args.column)
    records = build_directory(
        names,
        client,
        query_suffix=args.query_suffix,
        threshold=args.threshold,
        reference=args.reference,
    )
    write_csv(records, args.output)
    counts: dict[str, int] = {}
    for record in records:
        counts[record.status] = counts.get(record.status, 0) + 1
    summary = ", ".join(f"{k}={v}" for k, v in sorted(counts.items()))
    print(f"Wrote {len(records)} records to {args.output} ({summary})")
    return 0


def _cmd_distances(args: argparse.Namespace) -> int:
    client = PlacesClient()
    names = read_names_csv(args.input, column=args.column)
    for name in names:
        places = client.text_search(f"{name} {args.query_suffix}".strip(), max_results=1)
        if not places or places[0].latitude is None or places[0].longitude is None:
            print(f"{name}: not found")
            continue
        place = places[0]
        km = haversine_km(args.reference, Coordinates(place.latitude, place.longitude))
        print(
            f"{name} -> {place.name}: {format_distance(km)} "
            f"(~{walk_time_minutes(km):.0f} min walk, straight-line)"
        )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="placesmith",
        description="Verify and enrich local place lists with the Google Places API (New).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search Google Places for a query")
    p_search.add_argument("query", help="Free-text query, e.g. 'ramen restaurant Soho London'")
    p_search.add_argument("--max-results", type=int, default=5)
    p_search.set_defaults(func=_cmd_search)

    p_verify = sub.add_parser("verify", help="Verify a CSV of place names into a directory CSV")
    p_verify.add_argument("input", help="Input CSV with a name column")
    p_verify.add_argument("-o", "--output", default="directory.csv", help="Output CSV path")
    p_verify.add_argument("--column", default="name", help="Name column in the input CSV")
    p_verify.add_argument("--query-suffix", default="", help="Text appended to every search, e.g. 'London'")
    p_verify.add_argument("--threshold", type=float, default=85.0, help="Fuzzy-match threshold (0-100)")
    p_verify.add_argument(
        "--reference",
        type=_parse_latlon,
        default=None,
        help="Reference point 'lat,lon' for distance columns",
    )
    p_verify.set_defaults(func=_cmd_verify)

    p_dist = sub.add_parser("distances", help="Print distance from a reference point for each name")
    p_dist.add_argument("input", help="Input CSV with a name column")
    p_dist.add_argument("--column", default="name")
    p_dist.add_argument("--query-suffix", default="")
    p_dist.add_argument(
        "--reference",
        type=_parse_latlon,
        required=True,
        help="Reference point 'lat,lon', e.g. 51.5074,-0.1278",
    )
    p_dist.set_defaults(func=_cmd_distances)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except PlacesError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
