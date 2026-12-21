# Contributing to Voice Chat

We welcome contributions under the MIT license. Useful additions include speech and reply adapters, better interruption handling and examples of client integrations.

## How to Contribute

1. Fork the repository on GitHub.
2. Create a topic branch off `main` (e.g. `feat/transcription-adapter`).
3. Make your changes and run the test suite with mock providers.
4. Open a pull request describing the change.

## Development setup

```bash
pip install -e ".[dev]"
```

Use the [mock startup command](README.md#quick-start) to run all three stages without keys. To test live services, follow the [configuration instructions](README.md#configure-the-rest-api).

## Code style

```bash
ruff check src/ api/ tests/
```

## Testing

Tests use mock providers by default.

```bash
pytest -v
```

When adding a new provider, please add a corresponding fixture-based test that exercises the provider interface against canned responses. Don't add tests that hit live APIs in CI.

## Questions

Open an issue with the `question` label.
