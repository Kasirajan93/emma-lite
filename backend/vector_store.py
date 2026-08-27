"""
EMMA-Lite — Vector Store

Pipeline:
PDF → Clean text → Chunks → Embeddings → ChromaDB
"""

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

from .chunker import PDF_FOLDER, chunk_text
from .pdf_loader import extract_text_from_pdf


# Use the same embedding model we studied earlier.
embedding_function = SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)


# Create a local ChromaDB client.
client = chromadb.PersistentClient(path="data/chroma")


# Create or open the EMMA knowledge collection.
collection = client.get_or_create_collection(
    name="emma_knowledge",
    embedding_function=embedding_function
)


def build_vector_store():
    """Read PDFs, create chunks, and store them in ChromaDB."""

    pdf_files = list(PDF_FOLDER.glob("*.pdf"))

    total_chunks = 0

    for pdf_file in pdf_files:

        # Extract and clean PDF text.
        text = extract_text_from_pdf(pdf_file)

        # Split text into chunks.
        chunks = chunk_text(text)

        for chunk_number, chunk in enumerate(chunks, start=1):

            chunk_id = f"{pdf_file.stem}_{chunk_number}"

            collection.upsert(
                ids=[chunk_id],
                documents=[chunk],
                metadatas=[
                    {
                        "source": pdf_file.name,
                        "chunk": chunk_number
                    }
                ]
            )

            total_chunks += 1

    print(f"Stored {total_chunks} chunks in ChromaDB.")


if __name__ == "__main__":
    build_vector_store()