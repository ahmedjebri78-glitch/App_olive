"""Tapra client: Tunisian Derja speech-to-text and Tunisian text-to-speech.

Docs: https://www.tapra.tn/docs — base https://api.tapra.tn, `Authorization: Bearer tapra_sk_live_…`.
The key is read from backend/.env and never sent to the browser.
"""

from __future__ import annotations

import logging
import re

import httpx
from fastapi import HTTPException

from app.config import get_settings

logger = logging.getLogger(__name__)

MAX_TTS_CHARS = 1200  # spoken answers are short; keeps latency and cost low (API max is 5000)


def to_speakable(text: str, max_chars: int = MAX_TTS_CHARS) -> str:
    """Strip markdown, emojis and bracketed notes so the voice reads naturally."""
    t = re.sub(r"\[[^\]]*\]", " ", text)  # [Demo mode …], [1]
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"[*_#>`~|]+", " ", t)
    t = re.sub(r"^\s*[-•]\s*", "", t, flags=re.MULTILINE)
    t = re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > max_chars:
        cut = t[:max_chars]
        t = cut[: max(cut.rfind("."), cut.rfind("؟"), cut.rfind("!"), 200) + 1]
    return t


class VoiceService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def _headers(self) -> dict[str, str]:
        if not self.settings.tapra_api_key:
            raise HTTPException(status_code=503, detail="TAPRA_API_KEY is not configured on the server (backend/.env).")
        return {"Authorization": f"Bearer {self.settings.tapra_api_key}"}

    @staticmethod
    def _raise_for(resp: httpx.Response, what: str) -> None:
        if resp.status_code < 400:
            return
        try:
            message = resp.json().get("error", {}).get("message") or resp.text[:200]
        except ValueError:
            message = resp.text[:200]
        logger.warning("Tapra %s failed (%s): %s", what, resp.status_code, message)
        status = {401: 502, 402: 402, 403: 502, 413: 413, 429: 429}.get(resp.status_code, 502)
        raise HTTPException(status_code=status, detail=f"Tapra {what} error {resp.status_code}: {message}")

    async def transcribe(self, audio: bytes, filename: str, content_type: str) -> str:
        if not audio:
            raise HTTPException(status_code=400, detail="Empty audio.")
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                resp = await client.post(
                    f"{self.settings.tapra_base_url.rstrip('/')}/v1/audio/transcriptions",
                    headers=self._headers(),
                    files={"file": (filename or "speech.wav", audio, content_type or "audio/wav")},
                    data={
                        "model": self.settings.tapra_stt_model,
                        "language": "ar-AR",
                        "punctuation": "true",
                        "prompt": "Conversation en derja tunisienne avec un agriculteur sur les oliviers (zitoun, zitouna), maladies, irrigation, météo.",
                    },
                )
            except httpx.HTTPError as exc:
                raise HTTPException(status_code=502, detail=f"Tapra unreachable: {exc.__class__.__name__}") from exc
        self._raise_for(resp, "transcription")
        return (resp.json().get("text") or "").strip()

    async def speak(self, text: str, voice: str | None = None, max_chars: int = MAX_TTS_CHARS) -> bytes:
        speakable = to_speakable(text, max_chars)
        if not speakable:
            raise HTTPException(status_code=400, detail="Nothing to say.")
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                resp = await client.post(
                    f"{self.settings.tapra_base_url.rstrip('/')}/v1/audio/speech",
                    headers=self._headers(),
                    data={
                        "input": speakable,
                        "model": self.settings.tapra_tts_model,
                        "language": "aeb",
                        "voice": voice or self.settings.tapra_voice,
                        "style": "conversation",
                        "response_format": "mp3",
                    },
                )
            except httpx.HTTPError as exc:
                raise HTTPException(status_code=502, detail=f"Tapra unreachable: {exc.__class__.__name__}") from exc
        self._raise_for(resp, "speech")
        return resp.content

    async def voices(self) -> dict:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(f"{self.settings.tapra_base_url.rstrip('/')}/v1/voices")
        self._raise_for(resp, "voices")
        return resp.json()
