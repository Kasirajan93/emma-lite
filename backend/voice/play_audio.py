"""
EMMA-Lite - Phase 12
Windows WAV Audio Playback
"""

import ctypes
import os


def play_audio(audio_file):

    audio_file = os.path.abspath(audio_file)

    if not os.path.exists(audio_file):
        print(f"Audio file not found: {audio_file}")
        return

    print("Playing EMMA response...")

    result = ctypes.windll.winmm.mciSendStringW(
        f'open "{audio_file}" type waveaudio alias emma_audio',
        None,
        0,
        None
    )

    if result != 0:
        print("Could not open audio file.")
        return

    ctypes.windll.winmm.mciSendStringW(
        "play emma_audio wait",
        None,
        0,
        None
    )

    ctypes.windll.winmm.mciSendStringW(
        "close emma_audio",
        None,
        0,
        None
    )

    print("Playback finished.")


if __name__ == "__main__":

    play_audio("data/emma_response.wav")