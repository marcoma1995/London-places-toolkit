# Contributing

Thanks for your interest in placesmith.

## Development setup

```bash
git clone https://github.com/marcoma1995/london-places-toolkit.git
cd london-places-toolkit
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Running tests

```bash
pytest
```

The test suite does not call the Google Places API; network-facing code
is exercised through fakes. Please keep it that way — new tests should
not require an API key.

## Guidelines

- Keep functions small, typed, and documented with docstrings.
- New behaviour needs a test.
- Never commit API keys or personal data. Configuration comes from
  environment variables (see the README).
- Open an issue before large changes so we can agree on the approach.

## Reporting bugs

Please include the command or code snippet, what you expected, and what
happened instead. Redact any API keys from logs before posting.
