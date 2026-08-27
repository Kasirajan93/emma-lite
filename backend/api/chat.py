"""
EMMA-Lite - Phase 13.5
Chat API with Metrics
"""

import time

from fastapi import APIRouter
from pydantic import BaseModel, Field

from ..langgraph_qa import graph
from ..metrics import record_request


router = APIRouter(
    prefix="/api",
    tags=["Chat"],
)


# ---------------------------------------------------------
# Request model
# ---------------------------------------------------------

class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="User's question",
    )


# ---------------------------------------------------------
# Response model
# ---------------------------------------------------------

class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: list[str]
    action_result: str


# ---------------------------------------------------------
# Chat endpoint
# ---------------------------------------------------------

@router.post(
    "/chat",
    response_model=ChatResponse,
)
def chat(request: ChatRequest):

    start_time = time.perf_counter()

    try:

        result = graph.invoke({
            "question": request.question,
            "context": "",
            "answer": "",
            "sources": [],
            "action_result": "",
            "intent": "",
        })

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        record_request(
            endpoint="/api/chat",
            latency_ms=latency_ms,
            success=True,
        )

        return ChatResponse(
            question=request.question,
            answer=result.get(
                "answer",
                "I don't have enough information to answer that.",
            ),
            sources=result.get("sources", []),
            action_result=result.get(
                "action_result",
                "",
            ),
        )

    except Exception:

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        record_request(
            endpoint="/api/chat",
            latency_ms=latency_ms,
            success=False,
        )

        raise