"""
EMMA-Lite — Safe PDF Text Cleaner

Purpose:
Normalize common PDF extraction problems without changing
the meaning of the original text.
"""

import re


def clean_text(text):
    """
    Safely normalize text extracted from PDFs.
    """

    # Replace non-breaking spaces with normal spaces.
    text = text.replace("\u00a0", " ")

    # Remove spaces at the beginning/end of each line.
    text = "\n".join(line.strip() for line in text.splitlines())

    # Replace repeated whitespace/newlines with a single space.
    text = re.sub(r"\s+", " ", text)

    # Remove unnecessary spaces before punctuation.
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)

    return text.strip()


if __name__ == "__main__":

    sample_text = """
    EMMA FAMILY CLINIC

    Lunch Break:
    1:00 PM to 2:00
    PM

    Patients are requested to arrive 15
    minutes before their appointment.

    Emergency contact: 24-hour service.
    """

    print("BEFORE:")
    print(sample_text)

    cleaned = clean_text(sample_text)

    print("\nAFTER:")
    print(cleaned)