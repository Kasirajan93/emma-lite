"""
EMMA-Lite — PDF Chunking Pipeline

Pipeline:
PDF → PyMuPDF → Cleaning → Chunks
"""

from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from .pdf_loader import extract_text_from_pdf


PDF_FOLDER = Path("data/pdfs")


splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=75,
)


def chunk_text(text):
    """Split cleaned text into retrieval-friendly chunks."""
    return splitter.split_text(text)


if __name__ == "__main__":

    pdf_files = list(PDF_FOLDER.glob("*.pdf"))

    print(f"Found {len(pdf_files)} PDF files.")

    for pdf_file in pdf_files:

        text = extract_text_from_pdf(pdf_file)
        chunks = chunk_text(text)

        print("\n" + "=" * 60)
        print(f"FILE: {pdf_file.name}")
        print(f"NUMBER OF CHUNKS: {len(chunks)}")
        print("=" * 60)

        for i, chunk in enumerate(chunks, start=1):
            print(f"\n--- Chunk {i} ---")
            print(chunk)