# Voice Chat Starter Kit

[CI workflow](.github/workflows/ci.yml)

Send a text message or upload a recording. The REST API transcribes audio, generates a reply and converts the reply to speech. You can configure each stage independently or try the complete flow with local mocks.

## Architecture

```mermaid
flowchart LR
    Client[Browser or API client]
    Client -->|POST /api/chat/voice| Speech[Transcribe audio]
    Speech -->|Transcript| Replies[Generate a reply]
    Client -->|POST /api/chat/text| Replies
    Replies -->|Text reply| Client
    Replies -->|Voice request| Audio[Synthesize speech]
    Audio -->|Audio| Client
    Client -->|WS /api/chat/stream| Demo[Mock stream]
    Demo -->|Events| Client
```

## Quick Start

From the project root, install the package. For a demo without keys, use the [sample settings](.env.example). If you already have a local environment file, set all three provider options to `mock` for this demo. Check for exported provider variables that override the file.

```bash
pip install -e ".[dev]"
cp -n .env.example .env
uvicorn api.main:app --reload
```

In another terminal, start the demo.

```bash
streamlit run app.py
```

Mock mode uses a fixed transcript, a rotating set of replies and silent WAV audio. It requires no API keys.

## Configure the REST API

After installing the package, print the full configuration template.

```bash
python -m voice_chatbot --example
```

This lists the supported service IDs, credential fields and [built-in defaults](src/voice_chatbot/config.py) without reading your credentials. To enable live services, copy the relevant settings into the private `.env` file in the project root. Replace the demo reply setting with the corresponding field from the template. The original reply setting still works and takes priority over `VOICE_REPLY_PROVIDER` in the same file. Leave model overrides commented out to use the defaults.

The default transcription and reply services share one key. The alternative hosted reply service and speech synthesis each require separate keys. For local replies, start the local server and specify an installed model. You can use `mock` for any stage.

Restart the server with `uvicorn api.main:app --reload` after changing settings. The demo sidebar previews selections. The server reads its own configuration at startup.

## API Reference

### POST `/api/chat/text`

Send a text message and get a text response.

```bash
curl -X POST http://localhost:8000/api/chat/text \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, how are you?"}'
```

An example response follows.

```json
{"response": "I'm doing well, thanks for asking!", "session_id": "abc123..."}
```

### POST `/api/chat/voice`

Upload a recording and receive a spoken reply.

```bash
curl -X POST http://localhost:8000/api/chat/voice \
  -F "audio=@recording.wav" \
  -F "session_id=" \
  --output response.wav
```

### GET `/api/voices`

List voices from the configured speech service. Without an active speech service and key, the API lists the mock voice.

### GET `/api/health`

Returns provider status and configuration.

### WS `/api/chat/stream`

This endpoint uses mock providers. Each example line represents a separate message.

The client can send text or audio.

```jsonl
{"type": "text", "data": "Hello"}
{"type": "audio", "data": "<base64>", "format": "wav"}
```

For audio input, the server sends these events in order.

```jsonl
{"type": "transcript", "data": "..."}
{"type": "response_text", "data": "..."}
{"type": "audio_chunk", "data": "<base64>"}
{"type": "done"}
```

For text input, the server sends only `response_text` and `done`.

## Configuration

The [sample environment file](.env.example) configures the local demo. The API also accepts these variables through the process environment. Provider-specific model and voice IDs are optional.

| Setting | Effect |
|---------|--------|
| `SYSTEM_PROMPT` | Sets the initial instructions for each conversation |
| `MAX_CONVERSATION_TURNS` | Retains up to 20 turns by default |

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run tests (uses mock providers, no API keys needed)
pytest

# Run with coverage
pytest --cov=voice_chatbot --cov=api

# Lint
ruff check src/ api/ tests/

# Auto-fix lint issues
ruff check --fix src/ api/ tests/
```

## Project Structure

- [Pipeline](src/voice_chatbot/pipeline.py) runs transcription, reply generation and speech synthesis.
- [Conversation history](src/voice_chatbot/conversation.py) stores a limited number of turns per session.
- [Provider adapters](src/voice_chatbot/) implement each stage and supply mocks for local tests.
- [REST routes](api/routes.py) handle chat, voice discovery and health checks.
- [WebSocket routes](api/ws.py) run the streaming demo.
- [Streamlit app](app.py) displays the conversation and plays audio.

## License

MIT
