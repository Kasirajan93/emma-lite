"""
EMMA-Lite - Phase 13.5
Voice API with Metrics
"""

import time
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, File, UploadFile
from pydantic import BaseModel

from ..langgraph_qa import graph
from ..metrics import record_request
from ..voice.stt import transcribe_audio
from ..voice.tts import synthesize_speech
from ..voice.speech_normalizer import normalize_for_speech
from ..voice.config import OUTPUT_AUDIO


router = APIRouter(
    prefix="/api",
    tags=["Voice"],
)


# ---------------------------------------------------------
# Response model
# ---------------------------------------------------------

class VoiceResponse(BaseModel):
    question: str
    answer: str
    sources: list[str]
    action_result: str
    audio_file: str | None


# ---------------------------------------------------------
# Voice endpoint
# ---------------------------------------------------------

@router.post(
    "/voice",
    response_model=VoiceResponse,
)
async def voice(
    audio: UploadFile = File(...),
):
    """
    Process uploaded audio.

    Audio
        ↓
    STT
        ↓
    LangGraph
        ↓
    Speech normalization
        ↓
    Piper TTS
    """

    start_time = time.perf_counter()

    # -----------------------------------------------------
    # 1. Save uploaded audio temporarily
    # -----------------------------------------------------

    suffix = Path(
        audio.filename or ""
    ).suffix

    with NamedTemporaryFile(
        delete=False,
        suffix=suffix,
    ) as temp_file:

        temp_path = Path(temp_file.name)

        content = await audio.read()

        temp_file.write(content)

    try:

        # -------------------------------------------------
        # 2. Speech → Text
        # -------------------------------------------------

        question = transcribe_audio(
            temp_path
        )

        if not question:

            latency_ms = (
                time.perf_counter()
                - start_time
            ) * 1000

            record_request(
                endpoint="/api/voice",
                latency_ms=latency_ms,
                success=False,
            )

            return VoiceResponse(
                question="",
                answer="I couldn't understand the audio.",
                sources=[],
                action_result="",
                audio_file=None,
            )

        # -------------------------------------------------
        # 3. LangGraph
        # -------------------------------------------------

        result = graph.invoke({
            "question": question,
            "context": "",
            "answer": "",
            "sources": [],
            "action_result": "",
            "intent": "",
        })

        answer = result.get(
            "answer",
            "I don't have enough information to answer that.",
        )

        # -------------------------------------------------
        # 4. Speech normalization
        # -------------------------------------------------

        speech_text = normalize_for_speech(
            answer
        )

        # -------------------------------------------------
        # 5. Piper TTS
        # -------------------------------------------------

        output_file = synthesize_speech(
            speech_text,
            OUTPUT_AUDIO,
        )

        # -------------------------------------------------
        # 6. Record successful request
        # -------------------------------------------------

        latency_ms = (
            time.perf_counter()
            - start_time
        ) * 1000

        record_request(
            endpoint="/api/voice",
            latency_ms=latency_ms,
            success=True,
        )

        # -------------------------------------------------
        # 7. Return result
        # -------------------------------------------------

        return VoiceResponse(
            question=question,
            answer=answer,
            sources=result.get(
                "sources",
                [],
            ),
            action_result=result.get(
                "action_result",
                "",
            ),
            audio_file=str(output_file),
        )

    except Exception:

        latency_ms = (
            time.perf_counter()
            - start_time
        ) * 1000

        record_request(
            endpoint="/api/voice",
            latency_ms=latency_ms,
            success=False,
        )

        raise

    finally:

        # -------------------------------------------------
        # Remove temporary uploaded audio
        # -------------------------------------------------

        try:
            temp_path.unlink()
        except FileNotFoundError:
            pass