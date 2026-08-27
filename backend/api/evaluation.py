"""
EMMA-Lite - Phase 13.6
Evaluation API
"""

from fastapi import APIRouter

from ..evaluation import run_evaluation


router = APIRouter(
    prefix="/api",
    tags=["Evaluation"],
)


# ---------------------------------------------------------
# Evaluation endpoint
# ---------------------------------------------------------

@router.get("/evaluation")
def evaluation():

    return run_evaluation()