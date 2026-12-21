from pathlib import Path

import pytest

from voice_chatbot.__main__ import settings_template
from voice_chatbot.config import SERVICE_STAGES, VoiceChatConfig

SAMPLE = Path(__file__).resolve().parents[1] / ".env.example"
REPLY_FIELD = next(name for name, stage in SERVICE_STAGES.items() if stage.status == "Replies")


@pytest.fixture
def clean_settings(monkeypatch):
    for name in [*VoiceChatConfig.model_fields, "voice_reply_provider"]:
        monkeypatch.delenv(name.upper(), raising=False)
        monkeypatch.delenv(name, raising=False)


def test_demo_settings_are_offline(clean_settings):
    settings = VoiceChatConfig(_env_file=SAMPLE)
    assert all(getattr(settings, field) == "mock" for field in SERVICE_STAGES)


def test_original_reply_settings_override_sample(clean_settings, monkeypatch, tmp_path):
    original = VoiceChatConfig.model_fields[REPLY_FIELD].default
    assert getattr(VoiceChatConfig(_env_file=None), REPLY_FIELD) == original
    legacy = f"{REPLY_FIELD.upper()}={original}"
    path = tmp_path / ".env"
    path.write_text(f"VOICE_REPLY_PROVIDER=mock\n{legacy}\n")
    assert getattr(VoiceChatConfig(_env_file=path), REPLY_FIELD) == original
    monkeypatch.setenv(REPLY_FIELD.upper(), original)
    assert getattr(VoiceChatConfig(_env_file=SAMPLE), REPLY_FIELD) == original
    explicit = VoiceChatConfig(_env_file=SAMPLE, **{REPLY_FIELD: "mock"})
    assert getattr(explicit, REPLY_FIELD) == "mock"


def test_template_has_full_options_without_user_values(clean_settings, monkeypatch, tmp_path):
    for field in VoiceChatConfig.model_fields:
        if field.endswith("_api_key") or field.endswith("_model"):
            monkeypatch.setenv(field.upper(), "private-test-value")
    template = settings_template()
    assert "private-test-value" not in template
    for field in VoiceChatConfig.model_fields:
        assert f"{field.upper()}=" in template
    for stage in SERVICE_STAGES.values():
        for key, label in stage.options.items():
            assert f"# {label} = {key}" in template
    path = tmp_path / ".env"
    path.write_text(template)
    settings = VoiceChatConfig(_env_file=path)
    assert all(getattr(settings, field) == "mock" for field in SERVICE_STAGES)
