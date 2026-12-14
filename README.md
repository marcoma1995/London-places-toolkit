# placesmith

Verify and enrich a local list of places — restaurants, shops, venues —
against the Google Places API (New), and turn it into a clean, checked
directory you can trust.

📦 [PyPI](https://pypi.org/project/placesmith/) · MIT · Python 3.10+ · 23 tests, no network required

Local lists rot quickly. Names get typed from memory, places close,
addresses drift, and opening hours change. placesmith takes a CSV of
names you already have, searches Google Places for each one, fuzzy-matches
the candidates back to your entries, and writes a directory where every
row is flagged **verified**, **needs_review**, or **not_found** — so a
human only has to look at the borderline cases.

## Features

- **Places API (New) client** — Text Search and Place Details with field
  masks, so you only pay for the fields you use.
- **Fuzzy matching** — name/address normalisation (accents, punctuation,
  "&" vs "and", generic words) plus RapidFuzz scoring with a configurable
  threshold.
- **Opening hours** — parses Google's period format (including
  past-midnight and 24-hour opening) into a structure you can query with
  `is_open_at()` or print as a weekly summary.
- **Distances** — haversine distance from a reference point, with a rough
  walking-time estimate.
- **Directory builder** — merges local entries with Places data (address,
  status, rating, hours, contact details) into CSV/Excel-friendly records.
- **CLI** — `search`, `verify`, and `distances` subcommands.

## Installation

```bash
pip install placesmith
```

Requires Python 3.10+. Optional: `pip install "placesmith[dotenv]"` to
load configuration from a `.env` file.

## Configuration

placesmith needs a Google Places API key with the **Places API (New)**
enabled. Set it in the environment — never commit it to source control:

```bash
export GOOGLE_PLACES_API_KEY="your-key-here"
```

## Quickstart

Prepare a CSV with a `name` column:

```csv
name
Ramen Bar Soho
The Corner Bakery
Example Tapas
```

Verify it into a directory, with distances from a reference point:

```bash
placesmith verify places.csv -o directory.csv \
    --query-suffix "London" \
    --reference 51.5074,-0.1278
```

Or use the library directly:

```python
from placesmith import best_match, haversine_km, is_open_at, parse_opening_hours
from placesmith.geo import Coordinates
from placesmith.places_client import PlacesClient

client = PlacesClient()  # reads GOOGLE_PLACES_API_KEY
candidates = client.text_search("ramen restaurant Soho London")

match = best_match("Ramen Bar Soho", [c.name for c in candidates])
print(match.candidate, match.score, match.matched)

place = client.place_details(candidates[0].place_id)
hours = parse_opening_hours(place.opening_hours)
print(hours.summary())
```

Other commands:

```bash
placesmith search "tapas restaurant Richmond London"
placesmith distances places.csv --reference 51.5074,-0.1278
```

## How it works

```
local CSV ──► text search ──► fuzzy match ──► place details ──► directory CSV
                  │                │                │
           PlacesClient       matcher.py      hours.py / geo.py
```

1. **Search** — each local name is sent to Places Text Search.
2. **Match** — candidates are scored against the local name after
   normalisation; the best score wins.
3. **Enrich** — Place Details fills in address, business status, rating,
   opening hours, and contact fields.
4. **Flag** — confident matches on operating places are `verified`;
   weak matches or closed businesses are `needs_review`; empty results
   are `not_found`.

## Project layout

```
src/placesmith/
    places_client.py   Places API (New) client (search + details)
    matcher.py         normalisation, fuzzy matching, dedupe
    hours.py           opening-hours parsing and is_open_at()
    geo.py             haversine distance, walk-time estimates
    directory.py       merge local entries with Places data
    cli.py             command-line interface
tests/                 pytest suite (no network required)
examples/              sample input and a runnable example
```

## Roadmap

- [ ] Nearby Search and location-biased text search
- [ ] Photo and review field support (opt-in field masks)
- [ ] Excel (.xlsx) output alongside CSV
- [ ] Incremental re-verification: only re-check stale rows
- [ ] Caching layer to reduce repeat API calls

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md)
for setup and test instructions.

## License

MIT — see [LICENSE](LICENSE).
