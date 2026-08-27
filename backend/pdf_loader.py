"""
EMMA-Lite — PDF Loader

Pipeline:
PDF → PyMuPDF → Text Cleaner → Clean text
"""

from pathlib import Path
import pymupdf

from .text_cleaner import clean_text


PDF_FOLDER = Path("data/pdfs")


def extract_text_from_pdf(pdf_path):
    """Extract and clean text from one PDF."""

    document = pymupdf.open(pdf_path)

    pages_text = []

    for page in document:
        pages_text.append(page.get_text())

    raw_text = "\n".join(pages_text)

    # Clean the extracted PDF text.
    return clean_text(raw_text)


if __name__ == "__main__":

    pdf_files = list(PDF_FOLDER.glob("*.pdf"))

    print(f"Found {len(pdf_files)} PDF files.")

    for pdf_file in pdf_files:

        print("\n" + "=" * 60)
        print(f"FILE: {pdf_file.name}")
        print("=" * 60)

        text = extract_text_from_pdf(pdf_file)

        print(text)