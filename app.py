"""Streamlit demo for voice chat."""

import httpx
import streamlit as st

from voice_chatbot.config import KEY_LABELS, SERVICE_STAGES

API_BASE = "http://localhost:8000/api"
SERVICE_LABELS = {
    key: label for stage in SERVICE_STAGES.values() for key, label in stage.options.items()
}

st.set_page_config(page_title="Voice Chat", page_icon="🎙️", layout="wide")


def service_label(identifier: str) -> str:
    return SERVICE_LABELS.get(identifier, "Unknown service")


def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_id" not in st.session_state:
        st.session_state.session_id = ""


def get_provider_config() -> dict:
    """Sidebar controls for provider selection."""
    with st.sidebar:
        st.header("Provider Settings")
        st.caption("Preview only. Set credentials and active providers on the API server.")
        st.caption("Run `python -m voice_chatbot --example` for the full settings template.")

        selection = {
            field.removesuffix("_provider"): st.selectbox(
                stage.selector, list(stage.options), index=0, format_func=service_label
            )
            for field, stage in SERVICE_STAGES.items()
        }

        st.divider()
        st.subheader("API Keys")
        for key, label in KEY_LABELS.items():
            selection[key] = st.text_input(label, type="password")

        st.divider()

        if st.button("Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.session_id = ""
            st.rerun()

        return selection


def render_chat_history():
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if msg.get("audio"):
                st.audio(msg["audio"], format="audio/wav")


def send_text_message(text: str):
    """Send a text message through the API."""
    st.session_state.messages.append({"role": "user", "content": text})

    try:
        resp = httpx.post(
            f"{API_BASE}/chat/text",
            json={
                "message": text,
                "session_id": st.session_state.session_id or None,
            },
            timeout=30.0,
        )
        resp.raise_for_status()
        data = resp.json()
        st.session_state.session_id = data["session_id"]
        st.session_state.messages.append({"role": "assistant", "content": data["response"]})
    except httpx.HTTPError as exc:
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"Error: Could not reach the API. {exc}",
        })


def send_voice_message(audio_bytes: bytes):
    """Send an audio message through the voice API."""
    st.session_state.messages.append({"role": "user", "content": "🎤 [Voice message]"})

    try:
        resp = httpx.post(
            f"{API_BASE}/chat/voice",
            files={"audio": ("recording.wav", audio_bytes, "audio/wav")},
            data={"session_id": st.session_state.session_id or ""},
            timeout=60.0,
        )
        resp.raise_for_status()

        sid = resp.headers.get("x-session-id", "")
        if sid:
            st.session_state.session_id = sid

        audio_response = resp.content
        st.session_state.messages.append({
            "role": "assistant",
            "content": "🔊 [Voice response]",
            "audio": audio_response,
        })
    except httpx.HTTPError as exc:
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"Error: Voice processing failed. {exc}",
        })


def main():
    init_session_state()
    get_provider_config()

    st.title("Voice Chat")
    st.caption("Type a message or record a voice note.")

    render_chat_history()

    col1, col2 = st.columns([3, 1])

    with col1:
        text_input = st.chat_input("Type a message...")
        if text_input:
            send_text_message(text_input)
            st.rerun()

    with col2:
        audio_data = st.audio_input("Record audio", key="audio_recorder")
        if audio_data is not None:
            audio_bytes = audio_data.read()
            if audio_bytes:
                send_voice_message(audio_bytes)
                st.rerun()

    with st.sidebar:
        st.divider()
        session = st.session_state.session_id
        st.caption(f"Session {session[:8]}..." if session else "No active session")

        try:
            health = httpx.get(f"{API_BASE}/health", timeout=3.0)
            if health.status_code == 200:
                info = health.json()
                status = " · ".join(
                    f"{stage.status} {service_label(info[field])}"
                    for field, stage in SERVICE_STAGES.items()
                )
                st.success(f"API online · {status}")
            else:
                st.warning("API returned unexpected status")
        except httpx.HTTPError:
            st.error("API Offline — start the server with `uvicorn api.main:app`")


if __name__ == "__main__":
    main()
