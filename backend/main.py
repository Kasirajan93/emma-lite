"""
EMMA-Lite - Phase 13
FastAPI Application
"""

from fastapi import FastAPI

from .metrics import get_metrics
from .api.chat import router as chat_router
from .api.voice import router as voice_router
from .api.documents import router as documents_router
from .api.evaluation import router as evaluation_router


app = FastAPI(
    title="EMMA-Lite API",
    description="EMMA-Lite AI Assistant API",
    version="1.0.0",
)


# ---------------------------------------------------------
# Health
# ---------------------------------------------------------

@app.get("/api/health")
def health_check():

    return {
        "status": "ok",
        "service": "emma-lite",
    }


# ---------------------------------------------------------
# Metrics API
# ---------------------------------------------------------

@app.get("/api/metrics")
def metrics():

    return get_metrics()


# ---------------------------------------------------------
# Chat API
# ---------------------------------------------------------

app.include_router(chat_router)


# ---------------------------------------------------------
# Voice API
# ---------------------------------------------------------

app.include_router(voice_router)


app.include_router(documents_router)


app.include_router(evaluation_router)