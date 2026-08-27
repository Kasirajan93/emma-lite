"""
EMMA-Lite — ChromaDB Inspection

Purpose:
Verify that our chunks and metadata were stored correctly.
"""

import chromadb


# Open the existing local ChromaDB.
client = chromadb.PersistentClient(path="data/chroma")

# Open our EMMA knowledge collection.
collection = client.get_collection(name="emma_knowledge")


# Retrieve everything currently stored.
results = collection.get(
    include=["documents", "metadatas"]
)


print(f"Total stored chunks: {len(results['ids'])}")

for i, document_id in enumerate(results["ids"], start=1):

    print("\n" + "=" * 60)
    print(f"ID: {document_id}")
    print(f"Metadata: {results['metadatas'][i - 1]}")
    print("Document:")
    print(results["documents"][i - 1])