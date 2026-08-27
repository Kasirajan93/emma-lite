"""
EMMA-Lite — Semantic Retriever

Purpose:
Retrieve the most relevant knowledge chunks
from ChromaDB for a user question.
"""

import chromadb


# Open the existing ChromaDB.
client = chromadb.PersistentClient(path="data/chroma")

# Open the EMMA knowledge collection.
collection = client.get_collection(name="emma_knowledge")


def retrieve(query, top_k=2):
    """Retrieve the most relevant chunks for a query."""

    results = collection.query(
        query_texts=[query],
        n_results=top_k
    )

    return results


if __name__ == "__main__":

    query = "Is the clinic open on Sunday?"

    results = retrieve(query)

    print(f"Query: {query}")

    for i, document in enumerate(results["documents"][0], start=1):

        print(f"\n--- Result {i} ---")
        print("Document:", document)
        print("Metadata:", results["metadatas"][0][i - 1])