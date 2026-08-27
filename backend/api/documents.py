"""
EMMA-Lite - Phase 13.4
Document Upload API

Flow:

PDF Upload
    ↓
Save to data/pdfs
    ↓
PyMuPDF extraction
    ↓
Text cleaning
    ↓
Chunking
    ↓
Embeddings
    ↓
ChromaDB
"""

import sys
from pathlib import Path

from fastapi import APIRouter, File, UploadFile, HTTPException
from pydantic import BaseModel


# ---------------------------------------------------------
# Project paths
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

BACKEND_DIR = PROJECT_ROOT / "backend"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


PDF_FOLDER = PROJECT_ROOT / "data" / "pdfs"


# ---------------------------------------------------------
# Existing vector-store pipeline
# ---------------------------------------------------------

from ..vector_store import (
    build_vector_store,
    collection,
)


# ---------------------------------------------------------
# Router
# ---------------------------------------------------------

router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"],
)


# ---------------------------------------------------------
# Response model
# ---------------------------------------------------------

class DocumentUploadResponse(BaseModel):

    filename: str

    status: str

    message: str

    chunks_in_store: int


# ---------------------------------------------------------
# PDF Upload Endpoint
# ---------------------------------------------------------

@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
)
async def upload_document(
    file: UploadFile = File(...),
):
    """
    Upload a PDF and add its contents to ChromaDB.
    """

    # -----------------------------------------------------
    # 1. Validate filename
    # -----------------------------------------------------

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="No filename was provided.",
        )


    filename = Path(
        file.filename
    ).name


    # -----------------------------------------------------
    # 2. Validate PDF
    # -----------------------------------------------------

    if not filename.lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )


    # -----------------------------------------------------
    # 3. Create PDF directory
    # -----------------------------------------------------

    PDF_FOLDER.mkdir(
        parents=True,
        exist_ok=True,
    )


    # -----------------------------------------------------
    # 4. Save uploaded PDF
    # -----------------------------------------------------

    output_path = PDF_FOLDER / filename

    try:

        contents = await file.read()

        if not contents:

            raise HTTPException(
                status_code=400,
                detail="Uploaded PDF is empty.",
            )

        output_path.write_bytes(contents)

    except HTTPException:

        raise

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=f"Could not save uploaded PDF: {exc}",
        )


    # -----------------------------------------------------
    # 5. Build / update vector store
    # -----------------------------------------------------

    try:

        build_vector_store()

        total_chunks = collection.count()

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=f"PDF indexing failed: {exc}",
        )


    # -----------------------------------------------------
    # 6. Return response
    # -----------------------------------------------------

    return DocumentUploadResponse(

        filename=filename,

        status="success",

        message=(
            f"{filename} uploaded and indexed "
            "successfully."
        ),

        chunks_in_store=total_chunks,
    )