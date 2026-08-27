"""
EMMA-Lite - Phase 12C
Automatic Speech-End Detection

Records until the user stops speaking.
No fixed 5-second recording limit.
"""

import time
from pathlib import Path

import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write

from .config import (
    SAMPLE_RATE,
    CHANNELS,
    INPUT_AUDIO,
)


# ---------------------------------------------------------
# Voice activity configuration
# ---------------------------------------------------------

CHUNK_DURATION = 0.1          # seconds
SILENCE_DURATION = 1.2        # seconds
MIN_SPEECH_DURATION = 0.3     # seconds
START_TIMEOUT = 10.0          # seconds


# ---------------------------------------------------------
# Record audio
# ---------------------------------------------------------

def record_audio(output_file=INPUT_AUDIO):
    """
    Record microphone audio until speech ends.

    Recording starts automatically when speech is detected
    and stops after sufficient silence.
    """

    print("Listening...")
    print("Please speak now.")

    chunk_size = int(SAMPLE_RATE * CHUNK_DURATION)

    chunks = []
    speech_started = False
    speech_start_time = None
    silence_start_time = None
    listen_start_time = time.monotonic()

    # Estimate microphone noise before speech starts.
    noise_samples = []

    def callback(indata, frames, callback_time, status):

        nonlocal speech_started
        nonlocal speech_start_time
        nonlocal silence_start_time

        if status:
            print(f"Audio status: {status}")

        audio = indata.copy()

        # RMS volume
        rms = float(np.sqrt(np.mean(audio.astype(np.float32) ** 2)))

        # Adaptive noise estimate
        if not speech_started and len(noise_samples) < 10:
            noise_samples.append(rms)

        if noise_samples:
            noise_level = np.median(noise_samples)
        else:
            noise_level = 0.0

        # Dynamic speech threshold
        threshold = max(
            300.0,
            noise_level * 3.0
        )

        current_time = time.monotonic()

        if rms > threshold:

            if not speech_started:
                speech_started = True
                speech_start_time = current_time
                print("Speech detected.")

            silence_start_time = None

        elif speech_started:

            if silence_start_time is None:
                silence_start_time = current_time

            elif (
                current_time - silence_start_time
                >= SILENCE_DURATION
            ):
                raise sd.CallbackStop

        chunks.append(audio)

    try:

        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype="int16",
            blocksize=chunk_size,
            callback=callback,
        ):

            while True:

                time.sleep(CHUNK_DURATION)

                elapsed = (
                    time.monotonic()
                    - listen_start_time
                )

                # Prevent infinite waiting if nobody speaks.
                if (
                    not speech_started
                    and elapsed >= START_TIMEOUT
                ):
                    print("No speech detected.")
                    return None

                # Stop once enough speech has been recorded
                # and silence has been detected.
                if (
                    speech_started
                    and speech_start_time is not None
                    and elapsed >= MIN_SPEECH_DURATION
                    and silence_start_time is not None
                    and (
                        time.monotonic()
                        - silence_start_time
                        >= SILENCE_DURATION
                    )
                ):
                    break

    except sd.PortAudioError as exc:
        print(f"Microphone error: {exc}")
        return None

    if not chunks:
        print("No audio captured.")
        return None

    audio = np.concatenate(chunks, axis=0)

    output_file = Path(output_file)
    output_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    write(
        str(output_file),
        SAMPLE_RATE,
        audio,
    )

    print(f"Audio saved to: {output_file}")

    return output_file


# ---------------------------------------------------------
# Test
# ---------------------------------------------------------

if __name__ == "__main__":

    record_audio()