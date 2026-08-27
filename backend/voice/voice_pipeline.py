"""
EMMA-Lite - Phase 13B
Robust Complete Voice Pipeline

Flow:

Microphone
    ↓
faster-whisper
    ↓
Exit check
    ↓
LangGraph
    ↓
Speech normalizer
    ↓
Piper TTS
    ↓
Audio Playback
    ↓
Listening again
"""

from .microphone import record_audio
from .stt import transcribe_audio
from .tts import (
    synthesize_speech,
    play_audio,
)
from .speech_normalizer import normalize_for_speech
from .config import OUTPUT_AUDIO

from ..langgraph_qa import graph


# ---------------------------------------------------------
# Conversation Control
# ---------------------------------------------------------

EXIT_PHRASES = {
    "bye",
    "goodbye",
    "good bye",
    "exit",
    "quit",
    "see you",
    "see you later",
    "see you soon",
    "talk to you later",
}


def is_exit_command(text):
    """
    Detect a complete farewell/exit utterance.

    Ordinary words inside a question do not trigger exit.
    """

    if not text:
        return False

    normalized_text = (
        text.lower()
        .strip()
        .replace("-", " ")
    )

    normalized_text = " ".join(
        normalized_text.split()
    )

    normalized_text = normalized_text.strip(
        ".,!?;:"
    )

    return normalized_text in EXIT_PHRASES


# ---------------------------------------------------------
# Empty / failure result
# ---------------------------------------------------------

def empty_result():

    return {
        "question": "",
        "answer": "",
        "sources": [],
        "action_result": "",
        "audio_file": None,
        "exit": False,
    }


# ---------------------------------------------------------
# Voice Pipeline
# ---------------------------------------------------------

def process_audio():

    # -----------------------------------------------------
    # 1. Microphone → Audio
    # -----------------------------------------------------

    try:

        audio_file = record_audio()

    except Exception as exc:

        print(
            f"\nMicrophone error: {exc}"
        )

        return empty_result()

    if audio_file is None:

        return empty_result()

    # -----------------------------------------------------
    # 2. Speech → Text
    # -----------------------------------------------------

    try:

        question = transcribe_audio(
            audio_file
        )

    except Exception as exc:

        print(
            f"\nSpeech recognition error: {exc}"
        )

        return empty_result()

    if not question:

        print(
            "\nNo understandable speech detected."
        )

        return empty_result()

    print("\nTranscribed question:")
    print(question)

    # -----------------------------------------------------
    # 3. Exit Detection
    # -----------------------------------------------------

    if is_exit_command(question):

        print("\nExit command detected.")
        print("EMMA session ended.")

        return {
            "question": question,
            "answer": "",
            "sources": [],
            "action_result": "",
            "audio_file": None,
            "exit": True,
        }

    # -----------------------------------------------------
    # 4. LangGraph
    # -----------------------------------------------------

    try:

        result = graph.invoke({
            "question": question,
            "context": "",
            "answer": "",
            "sources": [],
            "action_result": "",
            "intent": "",
        })

    except Exception as exc:

        print(
            f"\nEMMA processing error: {exc}"
        )

        return {
            "question": question,
            "answer": (
                "I'm sorry, "
                "I couldn't process that request."
            ),
            "sources": [],
            "action_result": "",
            "audio_file": None,
            "exit": False,
        }

    # -----------------------------------------------------
    # 5. Answer
    # -----------------------------------------------------

    answer = result.get(
        "answer",
        "I don't have enough information to answer that.",
    )

    print("\nEMMA:")
    print(answer)

    # -----------------------------------------------------
    # 6. Speech Normalization
    # -----------------------------------------------------

    try:

        speech_text = normalize_for_speech(
            answer
        )

    except Exception as exc:

        print(
            f"\nSpeech normalization error: {exc}"
        )

        speech_text = answer

    print("\nGenerating speech...")
    print("\nSpeech text:")
    print(speech_text)

    # -----------------------------------------------------
    # 7. Piper TTS
    # -----------------------------------------------------

    try:

        output_file = synthesize_speech(
            speech_text,
            OUTPUT_AUDIO,
        )

    except Exception as exc:

        print(
            f"\nTTS error: {exc}"
        )

        output_file = None

    # -----------------------------------------------------
    # 8. Play Response
    # -----------------------------------------------------

    if output_file:

        print(
            f"Speech saved to: {output_file}"
        )

        print("Playing response...")

        playback_success = play_audio(
            output_file
        )

        if playback_success:

            print("Playback completed.")

        else:

            print(
                "Playback failed. "
                "Continuing conversation."
            )

    else:

        print(
            "Speech generation failed. "
            "Continuing conversation."
        )

    # -----------------------------------------------------
    # 9. Return Result
    # -----------------------------------------------------

    return {
        "question": question,
        "answer": answer,
        "sources": result.get(
            "sources",
            [],
        ),
        "action_result": result.get(
            "action_result",
            "",
        ),
        "audio_file": output_file,
        "exit": False,
    }


# ---------------------------------------------------------
# Continuous Voice Assistant
# ---------------------------------------------------------

if __name__ == "__main__":

    print("EMMA Voice Assistant")
    print("====================")
    print("Speak naturally.")
    print("Say goodbye when you want to exit.")
    print()

    while True:

        result = process_audio()

        # -------------------------------------------------
        # Exit
        # -------------------------------------------------

        if result.get("exit", False):

            break

        # -------------------------------------------------
        # No speech / recoverable failure
        # -------------------------------------------------

        question = result.get(
            "question",
            "",
        ).strip()

        if not question:

            print(
                "\nNo question detected. "
                "Listening again..."
            )

            continue

        # -------------------------------------------------
        # Display Result
        # -------------------------------------------------

        print("\nQuestion:")
        print(question)

        print("\nAnswer:")
        print(
            result.get(
                "answer",
                "",
            )
        )

        print("\nSources:")

        for source in result.get(
            "sources",
            [],
        ):

            print(
                "-",
                source,
            )

        print("\nAction result:")

        print(
            result.get(
                "action_result",
                "",
            )
        )

        print("\nAudio:")

        print(
            result.get(
                "audio_file",
                "",
            )
        )

        print("\nListening again...")