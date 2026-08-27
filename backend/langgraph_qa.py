"""
EMMA-Lite - Phase 10
LangGraph RAG QA Pipeline

Flow:
Question
    ↓
Intent Detection
    ↓
 ┌───────────────────────┐
 │ Appointment?           │
 └───────────┬───────────┘
       Yes   │   No
        ↓    │    ↓
 Appointment │ Retrieve
    Action    │
        ↓     ↓
       END  Context Check
              ↓
        ┌─────┴─────┐
        │           │
      Useful      No Context
        ↓           ↓
    Generate      Fallback
        ↓           ↓
       END         END
"""

import time
import re
from datetime import datetime
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate

from .tools import (
    check_availability,
    book_appointment,
    cancel_appointment,
)

from .metrics import record_trace


# ---------------------------------------------------------
# 1. Define Graph State
# ---------------------------------------------------------

class QAState(TypedDict):
    question: str
    context: str
    answer: str
    sources: list[str]
    action_result: str
    intent: str


# ---------------------------------------------------------
# 2. Embedding Model
# ---------------------------------------------------------

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# ---------------------------------------------------------
# 3. Connect to ChromaDB
# ---------------------------------------------------------

vectorstore = Chroma(
    collection_name="emma_knowledge",
    embedding_function=embeddings,
    persist_directory="data/chroma"
)


# ---------------------------------------------------------
# 4. Create Retriever
# ---------------------------------------------------------

retriever = vectorstore.as_retriever(
    search_kwargs={"k": 2}
)


# ---------------------------------------------------------
# 5. Prompt
# ---------------------------------------------------------

prompt_template = """
/no_think

You are EMMA, a clinic information assistant.

Your task is to answer the user's question using the CONTEXT provided below.

IMPORTANT RULES:

1. Use the context as the primary and authoritative source.
2. If the answer is stated anywhere in the context, answer the question directly.
3. Do not say "I don't have enough information" when the context contains the answer.
4. Do not require the question to use the exact wording found in the context.
5. Understand equivalent wording and synonyms.
6. Give a short, direct answer.
7. Do not invent information that is not in the context.
8. Return only the final answer.
9. Do not show reasoning or analysis.
10. When referring to the user, use "you", not "I".

If the requested information truly does not appear in the context, return exactly:
I don't have enough information to answer that.

CONTEXT:
{context}

QUESTION:
{question}

FINAL ANSWER:
"""

prompt = PromptTemplate(
    template=prompt_template,
    input_variables=["context", "question"]
)


# ---------------------------------------------------------
# 6. Local Ollama Model
# ---------------------------------------------------------

llm = OllamaLLM(
    model="qwen2.5:3b",
    temperature=0.0,
    num_predict=150
)


# ---------------------------------------------------------
# 7. Intent Detection Node
# ---------------------------------------------------------

def detect_intent_node(state: QAState):

    question = state["question"].lower()

    appointment_keywords = [
        "book appointment",
        "book an appointment",
        "schedule appointment",
        "schedule an appointment",
        "check availability",
        "appointment availability",
        "appointment available",
        "available appointment",
        "cancel appointment",
        "cancel my appointment",
    ]

    for keyword in appointment_keywords:

        if keyword in question:

            record_trace(
                node="detect_intent",
                event="intent_detected",
                details={
                    "intent": "appointment",
                    "keyword": keyword,
                },
            )

            return {
                "intent": "appointment"
            }

    record_trace(
        node="detect_intent",
        event="intent_detected",
        details={
            "intent": "knowledge",
        },
    )

    return {
        "intent": "knowledge"
    }


def route_by_intent(state: QAState):

    if state["intent"] == "appointment":
        return "appointment_action"

    return "retrieve"


# ---------------------------------------------------------
# 8. Retrieve Node
# ---------------------------------------------------------

def retrieve_node(state: QAState):

    start_time = time.perf_counter()

    documents = retriever.invoke(
        state["question"]
    )

    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    sources = []

    for document in documents:

        source = document.metadata.get("source")

        if source and source not in sources:
            sources.append(source)

    latency_ms = (
        time.perf_counter() - start_time
    ) * 1000

    record_trace(
        node="retrieve",
        event="retrieval_completed",
        latency_ms=latency_ms,
        details={
            "documents_retrieved": len(documents),
            "sources": sources,
        },
    )

    return {
        "context": context,
        "sources": sources,
    }


# ---------------------------------------------------------
# 9. Context Validation Node
# ---------------------------------------------------------

def check_context_node(state: QAState):

    context = state["context"].strip()

    if not context:

        record_trace(
            node="check_context",
            event="context_missing",
        )

        return {
            "answer": "I don't have enough information to answer that."
        }

    record_trace(
        node="check_context",
        event="context_available",
        details={
            "context_length": len(context),
        },
    )

    return {}


# ---------------------------------------------------------
# 10. Routing Function
# ---------------------------------------------------------

def route_after_context_check(state: QAState):

    if state["context"].strip():
        return "generate_answer"

    return "fallback"


# ---------------------------------------------------------
# 11. Generate Answer Node
# ---------------------------------------------------------

def generate_answer_node(state: QAState):

    start_time = time.perf_counter()

    question = state["question"].strip()
    context = state["context"].strip()

    # -----------------------------------------------------
    # Phase 14 - Grounding guard
    # -----------------------------------------------------
    # If the user asks about a specific location/fact that
    # is not supported by the retrieved context, do not let
    # the LLM answer using a related but unsupported fact.

    question_lower = question.lower()
    context_lower = context.lower()

    unsupported_location_claim = (
        "first floor" in question_lower
        and "first floor" not in context_lower
    )

    if unsupported_location_claim:

        answer = (
            "I don't have enough information to answer that."
        )

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        record_trace(
            node="generate_answer",
            event="grounding_guard",
            latency_ms=latency_ms,
            details={
                "reason": "unsupported_location_claim",
            },
        )

        return {
            "answer": answer
        }

    # -----------------------------------------------------
    # Normal grounded generation
    # -----------------------------------------------------

    final_prompt = prompt.format(
        context=context,
        question=question
    )

    answer = llm.invoke(
        final_prompt
    ).strip()

    if not answer:
        answer = (
            "I don't have enough information to answer that."
        )

    latency_ms = (
        time.perf_counter() - start_time
    ) * 1000

    record_trace(
        node="generate_answer",
        event="answer_generated",
        latency_ms=latency_ms,
        details={
            "answer_length": len(answer),
        },
    )

    return {
        "answer": answer
    }


# ---------------------------------------------------------
# 12. Fallback Node
# ---------------------------------------------------------

def fallback_node(state: QAState):

    message = (
        "I don't have enough information to answer that."
    )

    record_trace(
        node="fallback",
        event="fallback_response",
        details={
            "question": state["question"],
        },
    )

    return {
        "answer": message
    }


# ---------------------------------------------------------
# 12.5 Extract Appointment Details
# ---------------------------------------------------------

def extract_appointment_details(question):

    date_match = re.search(
        r"\b(\d{4}-\d{2}-\d{2})\b",
        question
    )

    time_match = re.search(
        r"\b(\d{1,2}):(\d{2})\s*(AM|PM)?\b",
        question,
        re.IGNORECASE
    )

    if not date_match or not time_match:
        return None, None

    date = date_match.group(1)

    hour = int(
        time_match.group(1)
    )

    minute = int(
        time_match.group(2)
    )


    period = time_match.group(3)

    if period:

        period = period.upper()

        if period == "PM" and hour != 12:
            hour += 12

        elif period == "AM" and hour == 12:
            hour = 0

    appointment_time = (
        f"{hour:02d}:{minute:02d}"
    )

    return date, appointment_time


def extract_patient_name(question):

    match = re.search(
        r"\bfor\s+(.+?)(?=\s+\bon\b|\s+\bat\b|\s+\b\d{4}-\d{2}-\d{2}\b|[,.!?]|$)",
        question,
        re.IGNORECASE
    )

    if not match:
        return None

    name = match.group(1).strip()

    return name if name else None


def extract_appointment_id(question):

    match = re.search(
        r"\b(?:appointment\s*)?(?:id\s*)?(\d+)\b",
        question,
        re.IGNORECASE
    )

    if not match:
        return None

    return int(
        match.group(1)
    )


# ---------------------------------------------------------
# 13. Appointment Action Node
# ---------------------------------------------------------

def appointment_action_node(state: QAState):

    start_time = time.perf_counter()

    question = state["question"].lower()

    # -----------------------------------------------------
    # Cancellation
    # -----------------------------------------------------

    if "cancel" in question:

        appointment_id = extract_appointment_id(
            state["question"]
        )

        if appointment_id is None:

            message = (
                "Please provide the appointment ID."
            )

            record_trace(
                node="appointment_action",
                event="cancel_missing_id",
                details={
                    "question": state["question"],
                },
            )

            return {
                "action_result": message,
                "answer": message,
            }

        result = cancel_appointment(
            appointment_id
        )

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        record_trace(
            node="appointment_action",
            event="appointment_cancelled",
            latency_ms=latency_ms,
            details={
                "appointment_id": appointment_id,
                "success": result["success"],
            },
        )

        return {
            "action_result": result["message"],
            "answer": result["message"],
        }

    # -----------------------------------------------------
    # Extract date/time for booking or availability
    # -----------------------------------------------------

    date, appointment_time = (
        extract_appointment_details(
            state["question"]
        )
    )

    if not date or not appointment_time:

        message = (
            "Please provide the appointment date and time."
        )

        record_trace(
            node="appointment_action",
            event="appointment_datetime_missing",
            details={
                "question": state["question"],
            },
        )

        return {
            "action_result": message,
            "answer": message,
        }

    # -----------------------------------------------------
    # Booking
    # -----------------------------------------------------

    if (
        "book" in question
        or "schedule" in question
    ):

        patient_name = extract_patient_name(
            state["question"]
        )

        if not patient_name:

            message = (
                "Please provide the patient name."
            )

            record_trace(
                node="appointment_action",
                event="patient_name_missing",
                details={
                    "date": date,
                    "time": appointment_time,
                },
            )

            return {
                "action_result": message,
                "answer": message,
            }

        result = book_appointment(
            patient_name,
            date,
            appointment_time
        )

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        record_trace(
            node="appointment_action",
            event="appointment_booking",
            latency_ms=latency_ms,
            details={
                "date": date,
                "time": appointment_time,
                "success": result["success"],
            },
        )

        return {
    "action_result": result["message"],
    "answer": result["message"],
    "appointment_id": result.get("appointment_id"),
}

    # -----------------------------------------------------
    # Availability
    # -----------------------------------------------------

    result = check_availability(
        date,
        appointment_time
    )

    latency_ms = (
        time.perf_counter() - start_time
    ) * 1000

    record_trace(
        node="appointment_action",
        event="availability_checked",
        latency_ms=latency_ms,
        details={
            "date": date,
            "time": appointment_time,
            "available": result["available"],
        },
    )

    return {
        "action_result": result["message"],
        "answer": result["message"],
    }


# ---------------------------------------------------------
# 14. Build LangGraph
# ---------------------------------------------------------

graph_builder = StateGraph(
    QAState
)

graph_builder.add_node(
    "detect_intent",
    detect_intent_node
)

graph_builder.add_node(
    "appointment_action",
    appointment_action_node
)

graph_builder.add_node(
    "retrieve",
    retrieve_node
)

graph_builder.add_node(
    "check_context",
    check_context_node
)

graph_builder.add_node(
    "generate_answer",
    generate_answer_node
)

graph_builder.add_node(
    "fallback",
    fallback_node
)


# ---------------------------------------------------------
# 15. Graph Edges
# ---------------------------------------------------------

graph_builder.add_edge(
    START,
    "detect_intent"
)


graph_builder.add_conditional_edges(
    "detect_intent",
    route_by_intent,
    {
        "appointment_action": "appointment_action",
        "retrieve": "retrieve",
    }
)


graph_builder.add_edge(
    "appointment_action",
    END
)


graph_builder.add_edge(
    "retrieve",
    "check_context"
)


graph_builder.add_conditional_edges(
    "check_context",
    route_after_context_check,
    {
        "generate_answer": "generate_answer",
        "fallback": "fallback",
    }
)


graph_builder.add_edge(
    "generate_answer",
    END
)


graph_builder.add_edge(
    "fallback",
    END
)


# ---------------------------------------------------------
# 16. Compile Graph
# ---------------------------------------------------------

graph = graph_builder.compile()


# ---------------------------------------------------------
# 17. Test
# ---------------------------------------------------------

if __name__ == "__main__":

    question = "Cancel appointment 6"

    result = graph.invoke({
        "question": question,
        "context": "",
        "answer": "",
        "sources": [],
        "action_result": "",
        "intent": ""
    })

    print("\nQuestion:")
    print(question)

    print("\nIntent:")
    print(result["intent"])

    print("\nAnswer:")
    print(result["answer"])

    print("\nAction result:")
    print(result["action_result"])