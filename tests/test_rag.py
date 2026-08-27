from backend.retriever import retrieve


def test_clinic_hours_retrieval():
    results = retrieve(
        "What time does the clinic start?",
        top_k=3
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    sources = [
        metadata.get("source")
        for metadata in metadatas
    ]

    assert len(documents) > 0
    assert "clinic_hours.pdf" in sources


def test_appointment_policy_retrieval():
    results = retrieve(
        "How early should an appointment be cancelled?",
        top_k=3
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    sources = [
        metadata.get("source")
        for metadata in metadatas
    ]

    assert len(documents) > 0
    assert "appointment_policy.pdf" in sources


def test_clinic_info_retrieval():
    results = retrieve(
        "Where is the clinic pharmacy located?",
        top_k=3
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    sources = [
        metadata.get("source")
        for metadata in metadatas
    ]

    assert len(documents) > 0
    assert "clinic_info.pdf" in sources
