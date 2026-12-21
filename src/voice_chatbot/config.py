from typing import NamedTuple

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings


class ServiceStage(NamedTuple):
    selector: str
    status: str
    options: dict[str, str]


# The keys match the REST health payload and the existing configuration fields.
SERVICE_STAGES = {
    "stt_provider": ServiceStage(
        "Transcription service", "Transcription",
        {"mock": "Mock", "whisper": "Hosted transcription"},
    ),
    "llm_provider": ServiceStage(
        "Reply service", "Replies",
        {
            "mock": "Mock",
            "openai": "Hosted service A",
            "anthropic": "Hosted service B",
            "ollama": "Local service",
        },
    ),
    "tts_provider": ServiceStage(
        "Speech synthesis service", "Speech",
        {"mock": "Mock", "elevenlabs": "Hosted speech"},
    ),
}
KEY_LABELS = {
    "openai_key": "Transcription and hosted service A key",
    "anthropic_key": "Hosted service B key",
    "elevenlabs_key": "Speech synthesis key",
}


class VoiceChatConfig(BaseSettings):
    """Central configuration for the voice chatbot pipeline."""

    stt_provider: str = "whisper"
    llm_provider: str = Field(
        default="openai", validation_alias=AliasChoices("llm_provider", "voice_reply_provider")
    )
    tts_provider: str = "elevenlabs"

    openai_api_key: str = ""
    anthropic_api_key: str = ""
    elevenlabs_api_key: str = ""

    openai_model: str = "gpt-4o-mini"
    anthropic_model: str = "claude-3-haiku-20240307"
    ollama_model: str = "llama3.1"
    ollama_base_url: str = "http://localhost:11434"

    elevenlabs_voice_id: str = "21m00Tcm4TlvDq8ikWAM"
    elevenlabs_model_id: str = "eleven_monolingual_v1"

    system_prompt: str = "Keep replies concise, helpful and conversational."
    max_conversation_turns: int = 20

    model_config = {"env_file": ".env", "extra": "ignore"}
