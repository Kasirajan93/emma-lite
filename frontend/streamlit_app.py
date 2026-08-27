import json
from pathlib import Path

import requests
import streamlit as st


# =========================================================
# EMMA-Lite - Final Streamlit Dashboard
# =========================================================

st.set_page_config(
    page_title="EMMA-Lite",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# Configuration
# =========================================================

API_URL = "http://127.0.0.1:8000"


# =========================================================
# Custom CSS
# =========================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 42px;
        font-weight: 700;
        margin-bottom: 0;
    }

    .subtitle {
        font-size: 18px;
        opacity: 0.75;
        margin-bottom: 25px;
    }

    .status-card {
        padding: 15px;
        border-radius: 10px;
        border: 1px solid rgba(128,128,128,0.25);
        text-align: center;
    }

    .feature-card {
        padding: 18px;
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,0.25);
        min-height: 130px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# Helper Functions
# =========================================================

def check_api():

    try:

        response = requests.get(
            f"{API_URL}/api/health",
            timeout=10,
        )

        if response.status_code == 200:
            return True, response.json()

        return False, {}

    except requests.RequestException:

        return False, {}


def ask_chat(question):

    response = requests.post(
        f"{API_URL}/api/chat",
        json={
            "question": question
        },
        timeout=120,
    )

    response.raise_for_status()

    return response.json()


def upload_document(uploaded_file):

    files = {
        "file": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            "application/pdf",
        )
    }

    response = requests.post(
        f"{API_URL}/api/documents/upload",
        files=files,
        timeout=300,
    )

    response.raise_for_status()

    return response.json()


def send_voice(audio_bytes, filename="recording.wav"):

    files = {
        "audio": (
            filename,
            audio_bytes,
            "audio/wav",
        )
    }

    response = requests.post(
        f"{API_URL}/api/voice",
        files=files,
        timeout=300,
    )

    response.raise_for_status()

    return response.json()


def get_evaluation():

    response = requests.get(
        f"{API_URL}/api/evaluation",
        timeout=300,
    )

    response.raise_for_status()

    return response.json()


def get_metrics():

    response = requests.get(
        f"{API_URL}/api/metrics",
        timeout=30,
    )

    response.raise_for_status()

    return response.json()


# =========================================================
# Session State
# =========================================================

if "messages" not in st.session_state:

    st.session_state.messages = []


# =========================================================
# Sidebar
# =========================================================

with st.sidebar:

    st.markdown("## 🏥 EMMA-Lite")

    st.caption(
        "AI-Powered Clinic Assistant"
    )

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "💬 Chat",
            "🎤 Voice Assistant",
            "📅 Appointments",
            "📄 Documents",
            "📊 Evaluation",
            "📈 Monitoring",
            "ℹ️ About",
        ],
    )

    st.divider()

    st.markdown("### System Status")

    healthy, health_data = check_api()

    if healthy:

        st.success("● API Online")

        st.caption(
            f"Service: {health_data.get('service', 'EMMA-Lite')}"
        )

    else:

        st.error("● API Offline")

        st.caption(
            "Start Uvicorn on port 8000."
        )

    st.divider()

    st.caption(
        "RAG • LangGraph • FastAPI • ChromaDB"
    )


# =========================================================
# Header
# =========================================================

st.markdown(
    '<div class="main-title">🏥 EMMA-Lite</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">AI-Powered Clinic Assistant</div>',
    unsafe_allow_html=True,
)


# =========================================================
# CHAT
# =========================================================

if page == "💬 Chat":

    st.header("💬 Chat with EMMA")

    st.write(
        "Ask questions about clinic information, "
        "services, policies, or appointments."
    )

    st.divider()

    # ---------------------------------------------
    # Display previous messages
    # ---------------------------------------------

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(
                message["content"]
            )

            if message.get("sources"):

                with st.expander("📄 Retrieved Sources"):

                    for source in message["sources"]:

                        st.write(
                            f"• {source}"
                        )

            if message.get("action_result"):

                with st.expander("⚙️ Action Result"):

                    st.write(
                        message["action_result"]
                    )

    # ---------------------------------------------
    # Chat input
    # ---------------------------------------------

    question = st.chat_input(
        "Ask EMMA-Lite a question..."
    )

    if question:

        st.session_state.messages.append(
            {
                "role": "user",
                "content": question,
            }
        )

        with st.chat_message("user"):

            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "EMMA-Lite is thinking..."
            ):

                try:

                    data = ask_chat(question)

                    answer = data.get(
                        "answer",
                        "I don't have enough information to answer that.",
                    )

                    sources = data.get(
                        "sources",
                        [],
                    )

                    action_result = data.get(
                        "action_result",
                        "",
                    )

                    st.markdown(answer)

                    if sources:

                        with st.expander(
                            "📄 Retrieved Sources"
                        ):

                            for source in sources:

                                st.write(
                                    f"• {source}"
                                )

                    if action_result:

                        with st.expander(
                            "⚙️ Action Result"
                        ):

                            st.write(
                                action_result
                            )

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "sources": sources,
                            "action_result": action_result,
                        }
                    )

                except requests.RequestException as e:

                    st.error(
                        f"API request failed: {e}"
                    )


# =========================================================
# VOICE ASSISTANT
# =========================================================

elif page == "🎤 Voice Assistant":

    st.header("🎤 Voice Assistant")

    st.write(
        "Speak to EMMA-Lite. Your voice is converted to text, "
        "processed through LangGraph, and converted back to speech."
    )

    st.divider()

    st.info(
        "Click the microphone below and ask your question."
    )

    audio_value = st.audio_input(
        "Record your question"
    )

    if audio_value:

        st.audio(
            audio_value
        )

        if st.button(
            "🚀 Send Voice Question",
            type="primary",
        ):

            with st.spinner(
                "Processing voice..."
            ):

                try:

                    data = send_voice(
                        audio_value.getvalue()
                    )

                    question = data.get(
                        "question",
                        "",
                    )

                    answer = data.get(
                        "answer",
                        "I couldn't understand the audio.",
                    )

                    sources = data.get(
                        "sources",
                        [],
                    )

                    action_result = data.get(
                        "action_result",
                        "",
                    )

                    audio_file = data.get(
                        "audio_file"
                    )

                    # ---------------------------------
                    # Transcribed question
                    # ---------------------------------

                    if question:

                        st.subheader(
                            "📝 Transcribed Question"
                        )

                        st.info(question)

                    # ---------------------------------
                    # Answer
                    # ---------------------------------

                    st.subheader(
                        "🤖 EMMA's Answer"
                    )

                    st.success(answer)

                    # ---------------------------------
                    # Sources
                    # ---------------------------------

                    if sources:

                        with st.expander(
                            "📄 Sources"
                        ):

                            for source in sources:

                                st.write(
                                    f"• {source}"
                                )

                    # ---------------------------------
                    # Action
                    # ---------------------------------

                    if action_result:

                        with st.expander(
                            "⚙️ Action Result"
                        ):

                            st.write(
                                action_result
                            )

                    # ---------------------------------
                    # TTS audio
                    # ---------------------------------

                    if audio_file:

                        st.subheader(
                            "🔊 EMMA's Voice Response"
                        )

                        audio_path = Path(
                            audio_file
                        )

                        if audio_path.exists():

                            st.audio(
                                audio_path.read_bytes(),
                                format="audio/wav",
                            )

                        else:

                            st.warning(
                                "The response audio was created, "
                                "but the audio file could not be opened "
                                "from the Streamlit process."
                            )

                except requests.RequestException as e:

                    st.error(
                        f"Voice API request failed: {e}"
                    )

                except Exception as e:

                    st.error(
                        f"Voice processing failed: {e}"
                    )


# =========================================================
# APPOINTMENTS
# =========================================================

elif page == "📅 Appointments":

    st.header("📅 Appointment Assistant")

    st.write(
        "Use natural language to check availability, "
        "book appointments, or cancel appointments."
    )

    st.divider()

    st.subheader(
        "Examples"
    )

    st.code(
        "Is an appointment available on 2099-01-10 at 10:00 AM?"
    )

    st.code(
        "Book an appointment for Deployment Demo Patient "
        "on 2099-12-25 at 11:30 AM."
    )

    st.code(
        "Cancel the appointment for Deployment Demo Patient."
    )

    st.divider()

    appointment_question = st.text_input(
        "Appointment request",
        placeholder="Enter your appointment request...",
    )

    if st.button(
        "📅 Submit Appointment Request",
        type="primary",
    ):

        if not appointment_question.strip():

            st.warning(
                "Please enter an appointment request."
            )

        else:

            with st.spinner(
                "Processing appointment request..."
            ):

                try:

                    data = ask_chat(
                        appointment_question
                    )

                    st.subheader(
                        "EMMA Response"
                    )

                    st.success(
                        data.get(
                            "answer",
                            "",
                        )
                    )

                    action_result = data.get(
                        "action_result",
                        "",
                    )

                    if action_result:

                        st.info(
                            action_result
                        )

                except requests.RequestException as e:

                    st.error(
                        f"Request failed: {e}"
                    )


# =========================================================
# DOCUMENTS
# =========================================================

elif page == "📄 Documents":

    st.header("📄 Clinic Knowledge Base")

    st.write(
        "Upload a clinic PDF. EMMA-Lite extracts, cleans, "
        "chunks, embeds and indexes the document in ChromaDB."
    )

    st.divider()

    uploaded_file = st.file_uploader(
        "Upload a clinic PDF",
        type=["pdf"],
    )

    if uploaded_file:

        st.write(
            f"Selected: **{uploaded_file.name}**"
        )

        if st.button(
            "📥 Upload & Index Document",
            type="primary",
        ):

            with st.spinner(
                "Uploading and indexing PDF..."
            ):

                try:

                    data = upload_document(
                        uploaded_file
                    )

                    st.success(
                        data.get(
                            "message",
                            "Document uploaded successfully.",
                        )
                    )

                    col1, col2 = st.columns(2)

                    with col1:

                        st.metric(
                            "Status",
                            data.get(
                                "status",
                                "unknown",
                            ),
                        )

                    with col2:

                        st.metric(
                            "Chunks in Store",
                            data.get(
                                "chunks_in_store",
                                0,
                            ),
                        )

                except requests.RequestException as e:

                    st.error(
                        f"Document upload failed: {e}"
                    )


# =========================================================
# EVALUATION
# =========================================================

elif page == "📊 Evaluation":

    st.header("📊 Evaluation")

    st.write(
        "Run the EMMA-Lite evaluation suite."
    )

    st.divider()

    if st.button(
        "▶ Run 15-Question Evaluation",
        type="primary",
    ):

        with st.spinner(
            "Running evaluation..."
        ):

            try:

                data = get_evaluation()

                total = data.get(
                    "total_questions",
                    0,
                )

                passed = data.get(
                    "passed",
                    0,
                )

                failed = data.get(
                    "failed",
                    0,
                )

                score = data.get(
                    "score_percent",
                    0,
                )

                col1, col2, col3, col4 = st.columns(4)

                with col1:

                    st.metric(
                        "Total Questions",
                        total,
                    )

                with col2:

                    st.metric(
                        "Passed",
                        passed,
                    )

                with col3:

                    st.metric(
                        "Failed",
                        failed,
                    )

                with col4:

                    st.metric(
                        "Score",
                        f"{score}%",
                    )

                if score == 100:

                    st.success(
                        "🎉 All evaluation questions passed!"
                    )

                else:

                    st.warning(
                        "Some evaluation questions did not pass."
                    )

                with st.expander(
                    "View Raw Evaluation Result"
                ):

                    st.json(data)

            except requests.RequestException as e:

                st.error(
                    f"Evaluation failed: {e}"
                )


# =========================================================
# MONITORING
# =========================================================

elif page == "📈 Monitoring":

    st.header("📈 Observability & Monitoring")

    st.write(
        "Monitor EMMA-Lite API activity and performance."
    )

    st.divider()

    if st.button(
        "🔄 Refresh Metrics",
        type="primary",
    ):

        with st.spinner(
            "Loading metrics..."
        ):

            try:

                data = get_metrics()

                st.subheader(
                    "API Metrics"
                )

                # -----------------------------------------
                # Try to display common metrics
                # -----------------------------------------

                if isinstance(data, dict):

                    numeric_items = []

                    for key, value in data.items():

                        if isinstance(
                            value,
                            (int, float),
                        ):

                            numeric_items.append(
                                (key, value)
                            )

                    if numeric_items:

                        columns = st.columns(
                            min(
                                len(numeric_items),
                                4,
                            )
                        )

                        for index, (
                            key,
                            value,
                        ) in enumerate(
                            numeric_items[:4]
                        ):

                            with columns[index]:

                                st.metric(
                                    key.replace(
                                        "_",
                                        " ",
                                    ).title(),
                                    value,
                                )

                with st.expander(
                    "View Complete Metrics"
                ):

                    st.json(data)

            except requests.RequestException as e:

                st.error(
                    f"Metrics request failed: {e}"
                )


# =========================================================
# ABOUT
# =========================================================

elif page == "ℹ️ About":

    st.header("ℹ️ About EMMA-Lite")

    st.write(
        """
        **EMMA-Lite** is an AI-powered clinic assistant designed
        to provide grounded clinic information and support
        appointment workflows.
        """
    )

    st.divider()

    st.subheader(
        "🏗️ Architecture"
    )

    st.code(
        """
User
 │
 ▼
Streamlit Dashboard
 │
 ▼
FastAPI
 │
 ▼
LangGraph Agent
 ├── RAG
 │    ├── PDF Loader
 │    ├── Text Cleaning
 │    ├── Chunking
 │    ├── Embeddings
 │    └── ChromaDB
 │
 └── Tools
      └── Appointment Operations

Voice:
Microphone
   ↓
STT
   ↓
LangGraph
   ↓
TTS
   ↓
Audio Response
        """,
        language="text",
    )

    st.subheader(
        "🧠 Technologies"
    )

    technologies = [
        "Python",
        "FastAPI",
        "Streamlit",
        "LangGraph",
        "RAG",
        "ChromaDB",
        "PDF processing",
        "Speech-to-Text",
        "Piper Text-to-Speech",
        "SQLite / appointment tools",
    ]

    for technology in technologies:

        st.write(
            f"• {technology}"
        )

    st.divider()

    st.subheader(
        "🎯 Project Demonstration"
    )

    st.write(
        """
        The final demonstration can show:

        1. Clinic question answering with PDF sources
        2. Safe fallback for unsupported questions
        3. Appointment availability
        4. Appointment booking
        5. Voice STT and TTS
        6. PDF upload and indexing
        7. Evaluation results
        8. API monitoring
        """
    )