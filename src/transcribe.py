from __future__ import annotations

import os
from pathlib import Path


def transcribe_audio(audio_path: Path) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "OPENAI_API_KEY is not configured. Audio transcription was skipped."

    try:
        from openai import OpenAI
    except ImportError:
        return "The openai package is not installed. Run: pip install -r requirements.txt"

    client = OpenAI(api_key=api_key)
    model = os.getenv("OPENAI_TRANSCRIBE_MODEL", "whisper-1")
    try:
        with audio_path.open("rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model=model,
                file=audio_file,
                response_format="text",
            )
        return str(transcript).strip()
    except Exception as exc:
        return f"Audio transcription failed: {type(exc).__name__}: {exc}"
