"""
EMMA-Lite - Voice Configuration
"""

from pathlib import Path


# Project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]


# Audio directory
AUDIO_DIR = PROJECT_ROOT / "data"


# Microphone
SAMPLE_RATE = 16000
CHANNELS = 1
RECORD_DURATION = 5


# Speech-to-Text
WHISPER_MODEL = "base"
WHISPER_DEVICE = "cpu"
WHISPER_COMPUTE_TYPE = "int8"
WHISPER_BEAM_SIZE = 5


# Text-to-Speech
PIPER_VOICE = PROJECT_ROOT / "en_US-lessac-medium.onnx"


# Audio files
INPUT_AUDIO = AUDIO_DIR / "test_audio.wav"
OUTPUT_AUDIO = AUDIO_DIR / "emma_response.wav"