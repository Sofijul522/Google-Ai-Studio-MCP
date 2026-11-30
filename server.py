import os
import base64
import io
import wave
from google import genai
from google.genai import types
from mcp.server.fastmcp import FastMCP

MODEL = os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
mcp = FastMCP(
    "Google AI Studio Narrator",
    stateless_http=True,
    host="0.0.0.0",
    port=int(os.getenv("PORT", "8000")),
)

@mcp.tool()
def generate_narration(
    text: str,
    language: str = "Hindi",
    voice: str = "Charon",
    style: str = "Deep, warm, cinematic male narrator; controlled dramatic storytelling; clear diction; natural pauses",
    emotion: str = "suspenseful",
    pace: str = "medium",
) -> dict:
    """Create narrator audio with Google AI Studio Gemini TTS. Returns base64 audio."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured on the hosting service.")
    if not text or not text.strip():
        raise ValueError("Please provide narration text.")

    client = genai.Client(
    api_key=api_key,
    http_options={"api_version": "v1beta"}
    )
    direction = (
        f"Speak in {language}. Narrator direction: {style}. "
        f"Emotional delivery: {emotion}. Pace: {pace}. "
        "Use expressive but natural voice acting, varied intonation, and meaningful pauses. "
        "Read the supplied words exactly; do not add an introduction or extra words."
    )
    response = client.models.generate_content(
        model=MODEL,
        contents=f"{direction}\n\nTEXT TO NARRATE:\n{text}",
        config=types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name=voice
                    )
                )
            ),
        ),
    )

    audio_data = None
    mime_type = "audio/wav"
    for candidate in (response.candidates or []):
        if candidate.content:
            for part in (candidate.content.parts or []):
                if part.inline_data and part.inline_data.data:
                    audio_data = part.inline_data.data
                    mime_type = part.inline_data.mime_type or mime_type
                    break
        if audio_data:
            break

    if audio_data is None:
        raise RuntimeError("No audio returned. Check model availability, API key, quota and billing.")

    # Some Gemini endpoints return raw 24 kHz PCM; wrap it as a playable WAV.
    if "pcm" in mime_type.lower() or mime_type.lower() == "audio/l16":
        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(24000)
            wav.writeframes(audio_data)
        audio_data = wav_buffer.getvalue()
        mime_type = "audio/wav"

    ext = "wav" if "wav" in mime_type.lower() else "audio"
    return {
        "filename": f"narration.{ext}",
        "mime_type": mime_type,
        "audio_base64": base64.b64encode(audio_data).decode("ascii"),
        "instructions": "Decode audio_base64 and save it using filename. This is a preset Gemini voice, not a clone of the reference narrator."
    }

@mcp.tool()
def narrator_presets() -> dict:
    """Show example Gemini TTS preset voice names."""
    return {
        "voices": ["Charon", "Kore", "Puck", "Fenrir", "Aoede", "Leda", "Orus", "Zephyr"],
        "suggested_narrator": "Charon",
        "note": "Voice availability may vary by model and account."
    }

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
