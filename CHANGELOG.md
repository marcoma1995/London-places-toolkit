# Changelog

All notable changes to this project will be documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project uses [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-13

### Added

- Google Places API (New) client: text search and place details with
  field masks and structured error handling.
- Fuzzy matching with name/address normalisation and configurable
  thresholds, plus near-duplicate removal.
- Opening-hours parser supporting past-midnight and 24-hour periods,
  with `is_open_at()` and weekly summaries.
- Haversine distances, walking-time estimates, and distance formatting.
- Directory builder merging local CSV entries with Places data, flagging
  each record verified / needs_review / not_found.
- CLI with `search`, `verify`, and `distances` subcommands.
- Test suite covering matching, hours, geo, and directory logic without
  network access.
