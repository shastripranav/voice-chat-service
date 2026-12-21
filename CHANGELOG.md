# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-05-18

### Added

- Independent provider interfaces for speech recognition, reply generation and speech synthesis
- Mock providers for all three stages — enables full-pipeline local dev without any API keys
- Hosted speech recognition and synthesis adapters, plus two hosted reply services and one local option
- WebSocket streaming API (`/api/chat/stream`) for real-time voice interactions
- REST API with text chat (`/api/chat/text`), voice chat (`/api/chat/voice`), voice listing, and health endpoints
- Pydantic-validated configuration loaded from environment variables (via `pydantic-settings`)
- Streamlit demo UI (`app.py`) for end-to-end testing across all providers
- Python 3.10, 3.11, and 3.12 support (matrix-tested in CI)
