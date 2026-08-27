"""
EMMA-Lite - Phase 12B
Speech Normalizer

Converts written text into more natural speech text.

This module is generic:
- No clinic-specific times
- No specific answers
- No hardcoded "8:00 AM" replacement
"""

import re


def normalize_times_for_speech(text: str) -> str:
    """
    Convert common written time formats into text that sounds
    more natural when spoken by a TTS engine.

    Examples:
        8:00 AM  -> 8 AM
        12:00 PM -> 12 PM
        8:30 AM  -> 8 30 AM
        12:05 PM -> 12 oh 5 PM
    """

    def replace_time(match):
        hour = match.group("hour")
        minute = match.group("minute")
        period = match.group("period")

        minute_value = int(minute)

        if minute_value == 0:
            return f"{hour} {period}"

        if minute_value < 10:
            return f"{hour} oh {minute_value} {period}"

        return f"{hour} {minute_value} {period}"

    pattern = re.compile(
        r"\b"
        r"(?P<hour>1[0-2]|0?[1-9])"
        r":"
        r"(?P<minute>[0-5][0-9])"
        r"\s*"
        r"(?P<period>AM|PM|am|pm)"
        r"\b"
    )

    return pattern.sub(replace_time, text)


def normalize_for_speech(text: str) -> str:
    """
    Apply all speech normalization rules.
    """

    if not text:
        return text

    text = normalize_times_for_speech(text)

    return text