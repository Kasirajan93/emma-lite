"""
EMMA-Lite - Phase 13B
Text-to-Speech using Piper

Responsibilities:
1. Convert text to WAV.
2. Play the generated WAV through the Windows speaker.
3. Recover gracefully from TTS or playback errors.
"""

import wave
import winsound

from piper import PiperVoice

from .config import (
    PIPER_VOICE,
    OUTPUT_AUDIO,
)


# ---------------------------------------------------------
# Piper voice
# ---------------------------------------------------------

voice = PiperVoice.load(
    str(PIPER_VOICE)
)


# ---------------------------------------------------------
# Text → Speech
# ---------------------------------------------------------

def synthesize_speech(
    text,
    output_file=OUTPUT_AUDIO,
):
    """
    Convert text into a WAV audio file.

    Returns:
        Path: Generated audio path.
        None: If synthesis fails.
    """

    try:

        with wave.open(
            str(output_file),
            "wb",
        ) as wav_file:

            voice.synthesize_wav(
                text,
                wav_file,
            )

        return output_file

    except Exception as exc:

        print(
            f"Speech synthesis error: {exc}"
        )

        return None


# ---------------------------------------------------------
# Audio Playback
# ---------------------------------------------------------

def play_audio(audio_file):
    """
    Play a WAV file using the Windows audio system.

    Playback is synchronous, so EMMA waits until the
    response has finished playing before listening again.

    Returns:
        True: Playback successful.
        False: Playback failed.
    """

    if not audio_file:

        return False

    try:

        winsound.PlaySound(
            str(audio_file),
            winsound.SND_FILENAME,
        )

        return True

    except Exception as exc:

        print(
            f"Audio playback error: {exc}"
        )

        return False


# ---------------------------------------------------------
# Test
# ---------------------------------------------------------

if __name__ == "__main__":

    text = (
        "Hello, I am EMMA. "
        "How can I help you?"
    )

    print("Generating speech...")

    output = synthesize_speech(text)

    if output:

        print(
            f"Speech saved to: {output}"
        )

        print("Playing speech...")

        if play_audio(output):

            print("Playback completed.")

        else:

            print("Playback failed.")

    else:

        print(
            "Speech generation failed."
        )