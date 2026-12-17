"""Voice assistant ("Jarvis"): Tunisian speech in → chatbot → Tunisian voice out (Tapra)."""

from __future__ import annotations

import base64
import logging
import time
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.auth import get_optional_user
from app.database import get_db
from app.models.db_models import User
from app.schemas.api_schemas import ChatMessageRequest, VoiceSpeakRequest, VoiceTurnResponse
from app.services.chatbot_service import ChatbotService
from app.services.voice_service import VoiceService

router = APIRouter(prefix="/voice", tags=["Voice Assistant (Tapra)"])
logger = logging.getLogger("oliveshield.voice")

MAX_AUDIO_BYTES = 15 * 1024 * 1024


@router.get("/voices", summary="List Tunisian voices available for speech")
async def list_voices() -> dict:
    return await VoiceService().voices()


@router.post("/transcribe", summary="Transcribe Tunisian Derja speech to text")
async def transcribe(file: UploadFile = File(...)) -> dict[str, str]:
    audio = await file.read()
    if len(audio) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Audio too long.")
    text = await VoiceService().transcribe(audio, file.filename or "speech.wav", file.content_type or "audio/wav")
    return {"text": text}


@router.post("/speak", summary="Speak text with a Tunisian voice (returns MP3)")
async def speak(payload: VoiceSpeakRequest) -> Response:
    audio = await VoiceService().speak(payload.text, payload.voice)
    logger.info("speak: %d chars -> %d bytes mp3 (voice=%s)", len(payload.text), len(audio), payload.voice or "default")
    return Response(content=audio, media_type="audio/mpeg")


@router.post("/converse", response_model=VoiceTurnResponse, summary="One voice turn: speech → AI answer → Tunisian voice")
async def converse(
    file: UploadFile = File(...),
    farm_id: str = Form(default="farm-sfax-01"),
    conversation_id: Optional[str] = Form(default=None),
    voice: Optional[str] = Form(default=None),
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_user),
) -> VoiceTurnResponse:
    audio = await file.read()
    if len(audio) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Audio too long.")

    t0 = time.perf_counter()
    logger.info("voice turn: received %d bytes (%s, %s)", len(audio), file.filename, file.content_type)
    service = VoiceService()
    transcript = await service.transcribe(audio, file.filename or "speech.wav", file.content_type or "audio/wav")
    logger.info("voice turn: transcript (%.1fs) %r", time.perf_counter() - t0, transcript[:120])
    if not transcript:
        raise HTTPException(status_code=422, detail="No speech detected.")

    chat = await ChatbotService().send_message(
        db,
        ChatMessageRequest(
            message=transcript[:2000],
            farm_id=farm_id,
            conversation_id=conversation_id or None,
            preferred_language="ar",
            response_style="voice",
        ),
        user_id=user.id if user else None,
    )

    chosen_voice = voice or service.settings.tapra_voice
    audio_b64, tts_error = None, None
    try:
        # Spoken turns stay short; a long fallback answer is still shown in full as text.
        audio_b64 = base64.b64encode(await service.speak(chat.reply, chosen_voice, max_chars=450)).decode("ascii")
    except HTTPException as exc:  # still return the text answer if only the voice failed
        tts_error = str(exc.detail)
    logger.info(
        "voice turn: done in %.1fs (llm=%s, tts=%s)",
        time.perf_counter() - t0,
        chat.llm_provider,
        "ok" if audio_b64 else f"failed: {tts_error}",
    )

    return VoiceTurnResponse(
        transcript=transcript,
        reply=chat.reply,
        conversation_id=chat.conversation_id,
        audio_base64=audio_b64,
        voice=chosen_voice,
        is_demo_mode=chat.is_demo_mode,
        llm_provider=chat.llm_provider,
        rag_sources=chat.rag_sources,
        tts_error=tts_error,
    )
