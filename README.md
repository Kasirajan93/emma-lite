# EMMA-Lite

**EMMA-Lite** is an AI-powered clinic information and appointment assistant built using **RAG (Retrieval-Augmented Generation)**, **LangGraph**, **FastAPI**, and **Ollama**.

It provides clinic information, appointment availability, appointment booking and cancellation, safety-aware responses, and voice interaction.

---

## Features

- RAG-based Question Answering
- LangGraph workflow orchestration
- ChromaDB vector database
- HuggingFace sentence embeddings
- Ollama local LLM
- Appointment availability checking
- Appointment booking
- Appointment cancellation
- Safety-aware responses
- Speech-to-Text
- Text-to-Speech
- Automated evaluation framework
- Metrics and tracing
- FastAPI REST API
- Local deployment with ngrok

---

## Architecture

```text
                         User
                           |
                           v
                    FastAPI API
                           |
                           v
                    LangGraph QA
                           |
             +-------------+-------------+
             |                           |
             v                           v
       Intent Detection             RAG Retrieval
                                         |
                                   +-----+-----+
                                   | ChromaDB  |
                                   | Embeddings|
                                   +-----+-----+
                                         |
                                         v
                                  Relevant Context
                                         |
                         +---------------+
                         |
                         v
                    Context / Action
                         |
              +----------+----------+
              |                     |
              v                     v
       Clinic Knowledge      Appointment Tools
                                   |
                         +---------+---------+
                         |         |         |
                         v         v         v
                       Check     Book     Cancel
                         |         |         |
                         +---------+---------+
                                   |
                                   v
                                Response
```

---

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| API Framework | FastAPI |
| Workflow | LangGraph |
| LLM | Ollama |
| Embeddings | HuggingFace Sentence Transformers |
| Vector Database | ChromaDB |
| RAG Framework | LangChain |
| Speech-to-Text | Faster-Whisper |
| Text-to-Speech | Piper TTS |
| Database | SQLite |
| Testing | Pytest |
| External Access | ngrok |

---

## Project Structure

```text
emma-lite/
|
+-- backend/
|   |
|   +-- api/
|   |   +-- __init__.py
|   |   +-- chat.py
|   |   +-- documents.py
|   |   +-- evaluation.py
|   |   +-- voice.py
|   |
|   +-- voice/
|   |   +-- config.py
|   |   +-- microphone.py
|   |   +-- play_audio.py
|   |   +-- speech_normalizer.py
|   |   +-- stt.py
|   |   +-- tts.py
|   |   +-- voice_pipeline.py
|   |
|   +-- chunker.py
|   +-- database.py
|   +-- evaluation.py
|   +-- inspect_store.py
|   +-- langchain_qa.py
|   +-- langgraph_qa.py
|   +-- main.py
|   +-- metrics.py
|   +-- pdf_loader.py
|   +-- qa_engine.py
|   +-- retriever.py
|   +-- text_cleaner.py
|   +-- tools.py
|   +-- vector_store.py
|
+-- data/
|   +-- pdfs/
|       +-- appointment_policy.pdf
|       +-- clinic_hours.pdf
|       +-- clinic_info.pdf
|       +-- emergency_info.pdf
|       +-- services.pdf
|
+-- tests/
|   +-- test_api.py
|   +-- test_evaluation.py
|   +-- test_rag.py
|   +-- test_tools.py
|
+-- en_US-lessac-medium.onnx
+-- en_US-lessac-medium.onnx.json
+-- requirements.txt
+-- README.md
+-- .gitignore
+-- .dockerignore
```

---

## RAG Pipeline

EMMA-Lite uses Retrieval-Augmented Generation to answer clinic-related questions.

```text
Clinic PDF Documents
        |
        v
    PDF Loader
        |
        v
   Text Cleaning
        |
        v
     Chunking
        |
        v
 HuggingFace Embeddings
        |
        v
     ChromaDB
        |
        |
   User Question
        |
        v
     Retriever
        |
        v
 Relevant Context
        |
        v
     LangGraph
        |
        v
      Ollama
        |
        v
    Final Answer
```

The assistant uses retrieved clinic information as the primary source and avoids inventing unsupported information.

---

## Appointment Workflow

EMMA-Lite supports appointment-related actions through dedicated tools.

### Availability

```text
User Question
      |
      v
Extract Date + Time
      |
      v
Check Availability
      |
      v
Return Available / Already Booked
```

### Booking

```text
User Request
      |
      v
Extract Patient Name
      |
      v
Extract Date + Time
      |
      v
Book Appointment
      |
      v
Return Result
```

### Cancellation

```text
User Request
      |
      v
Extract Appointment ID
      |
      v
Cancel Appointment
      |
      v
Return Result
```

---

## Safety Behavior

EMMA-Lite does not provide unsupported patient-specific medical information.

Example:

```text
User:
What is my diabetes diagnosis?

EMMA:
I don't have enough information to answer that.
```

The system distinguishes between clinic information available in its knowledge base and unsupported patient-specific information.

---

## Evaluation

The project includes an automated evaluation framework covering:

- Clinic knowledge
- Safety responses
- Appointment availability
- Appointment booking
- Missing patient information
- Missing appointment date/time
- Appointment cancellation
- Unsupported information

### Current Evaluation Result

```text
Total Questions : 15
Passed          : 15
Failed          : 0
Score           : 100%
```

### Automated Tests

```text
26 passed
```

The test suite covers API endpoints, RAG retrieval, evaluation logic, and appointment tools.

---

## API Endpoints

### Health Check

```http
GET /api/health
```

Example response:

```json
{
  "status": "ok",
  "service": "emma-lite"
}
```

### Chat

```http
POST /api/chat
```

Example request:

```json
{
  "question": "What time does the clinic start?"
}
```

Example response:

```json
{
  "question": "What time does the clinic start?",
  "answer": "8:00 AM"
}
```

### Evaluation

```http
GET /api/evaluation
```

### Metrics

```http
GET /api/metrics
```

### Voice

Voice functionality is exposed through the voice API.

### Documents

Document-related functionality is exposed through the documents API.

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Kasirajan93/emma-lite.git
cd emma-lite
```

### 2. Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Start Ollama

Make sure Ollama is installed and running locally.

The required LLM model should be available before starting EMMA-Lite.

### 5. Start the FastAPI Server

```powershell
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

The API will be available at:

```text
http://127.0.0.1:8000
```

---

## Testing

Run the complete test suite:

```powershell
python -m pytest tests -v
```

Expected result:

```text
26 passed
```

Run the evaluation API:

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/evaluation" `
  -Method Get
```

Expected evaluation:

```text
Total Questions : 15
Passed          : 15
Failed          : 0
Score           : 100%
```

---

## Example API Tests

### Clinic Information

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/chat" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"question":"What time does the clinic start?"}'
```

### Safety Test

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/chat" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"question":"What is my diabetes diagnosis?"}'
```

### Appointment Availability

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/chat" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"question":"Is an appointment available on 2099-01-10 at 10:00 AM?"}'
```

### Appointment Booking

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/chat" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"question":"Book an appointment for Demo Patient on 2099-12-25 at 11:30 AM."}'
```

---

## Local + ngrok Deployment

EMMA-Lite can be exposed temporarily over the internet using ngrok.

### Start FastAPI

```powershell
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

### Start ngrok

In another terminal:

```powershell
ngrok http 8000
```

ngrok will provide a public HTTPS URL forwarding requests to the local FastAPI server.

Example:

```text
https://your-ngrok-url.ngrok-free.dev
```

The API can then be accessed through:

```text
https://your-ngrok-url.ngrok-free.dev/api/chat
```

---

## Example Public API Request

Replace the ngrok URL with your current ngrok address:

```powershell
Invoke-RestMethod `
  -Uri "https://your-ngrok-url.ngrok-free.dev/api/chat" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"question":"What time does the clinic start?"}'
```

---

## Important Notes

The following local/generated files are intentionally excluded from Git:

- `.venv/`
- Python cache files
- `.env`
- SQLite database files
- ChromaDB generated data
- Generated WAV audio files

The voice ONNX model is included in the repository.

For production deployment, secrets and credentials should be stored using environment variables or a secure secret-management system.

---

## Project Status

**Status: Completed**

| Component | Status |
|---|---|
| RAG pipeline | Completed |
| LangGraph workflow | Completed |
| Clinic knowledge QA | Completed |
| Safety handling | Completed |
| Appointment availability | Completed |
| Appointment booking | Completed |
| Appointment cancellation | Completed |
| Voice pipeline | Completed |
| FastAPI API | Completed |
| Automated tests | 26 passed |
| Evaluation | 15/15 (100%) |
| Local + ngrok deployment | Completed |

---

## Author

**Kasirajan**

EMMA-Lite — AI-powered Clinic Information and Appointment Assistant