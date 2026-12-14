"""Example: verify a small list of places into a directory CSV.

Usage:
    export GOOGLE_PLACES_API_KEY="your-key-here"
    python examples/verify_directory.py

Reads examples/sample_input.csv, verifies each entry against Google
Places, and writes directory.csv in the current directory. The sample
names are generic; swap in your own list to see real results.
"""

from pathlib import Path

from placesmith.directory import build_directory, read_names_csv, write_csv
from placesmith.geo import Coordinates
from placesmith.places_client import PlacesClient

# A public reference point: Charing Cross, London.
REFERENCE = Coordinates(51.5074, -0.1278)


def main() -> None:
    input_path = Path(__file__).with_name("sample_input.csv")
    names = read_names_csv(input_path)

    client = PlacesClient()
    records = build_directory(
        names,
        client,
        query_suffix="London",
        reference=REFERENCE,
    )
    out = write_csv(records, "directory.csv")
    for record in records:
        print(f"{record.local_name}: {record.status} ({record.matched_name or 'no match'})")
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
