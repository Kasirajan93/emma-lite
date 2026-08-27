"""
EMMA-Lite - Phase 13A
Speech-to-Text using faster-whisper

Includes error recovery so one failed transcription
does not terminate the voice assistant.
"""

from faster_whisper import WhisperModel

from .config import (
    WHISPER_MODEL,
    WHISPER_DEVICE,
    WHISPER_COMPUTE_TYPE,
    WHISPER_BEAM_SIZE,
    INPUT_AUDIO,
)


# ---------------------------------------------------------
# Whisper model
# ---------------------------------------------------------

model = WhisperModel(
    WHISPER_MODEL,
    device=WHISPER_DEVICE,
    compute_type=WHISPER_COMPUTE_TYPE,
)


# ---------------------------------------------------------
# Speech → Text
# ---------------------------------------------------------

def transcribe_audio(audio_file=INPUT_AUDIO):
    """
    Convert an audio file into text.

    Returns:
        str: Transcribed text.
        Empty string if transcription fails.
    """

    

    try:

        segments, info = model.transcribe(
            str(audio_file),
            beam_size=WHISPER_BEAM_SIZE,
        )

        text = " ".join(
            segment.text.strip()
            for segment in segments
        )

        return text.strip()

    except Exception as exc:

        print(f"Speech recognition error: {exc}")

        return ""


# ---------------------------------------------------------
# Test
# ---------------------------------------------------------

if __name__ == "__main__":

    print("Transcribing audio...")

    text = transcribe_audio()

    print("\nTranscribed text:")
    print(text)