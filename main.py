"""
main.py
-------
FastAPI wrapper around your existing RAG chatbot logic.
This is the file that replaces Streamlit as the entry point
when you want to serve the chatbot as a proper REST API.

Endpoints:
  POST /query      — ask a question about an already-uploaded PDF
  POST /upload     — upload a PDF file to the server
  GET  /health     — health check (interviewers ALWAYS look for this)
  GET  /docs       — auto-generated Swagger UI (free, built into FastAPI)
"""

import os
import shutil
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from rag_engine import get_answer


# ── App setup ─────────────────────────────────────────────────────────────────

app = FastAPI(
    title       = "RAG PDF Chatbot API",
    description = "REST API for querying PDF documents using LangChain + ChromaDB + Gemini",
    version     = "1.0.0",
)

# Allow any frontend (Streamlit, React, Postman) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins  = ["*"],
    allow_methods  = ["*"],
    allow_headers  = ["*"],
)

UPLOAD_DIR = Path("./uploaded_pdfs")
UPLOAD_DIR.mkdir(exist_ok=True)


# ── Request / Response schemas ────────────────────────────────────────────────

class QueryRequest(BaseModel):
    question : str
    pdf_name : str                    # filename of a previously uploaded PDF

    model_config = {
        "json_schema_extra": {
            "example": {
                "question": "What is the main conclusion of this document?",
                "pdf_name": "report.pdf",
            }
        }
    }

class QueryResponse(BaseModel):
    question    : str
    answer      : str
    source_pages: list[int]
    pdf_name    : str

class HealthResponse(BaseModel):
    status : str
    message: str


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check():
    """
    Health check endpoint.
    Returns 200 if the API is running.
    Used by Docker, Kubernetes, and load balancers to verify the app is alive.
    """
    return HealthResponse(
        status = "ok",
        message= "RAG PDF Chatbot API is running",
    )


@app.post("/upload", tags=["PDF"])
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload a PDF file to the server.
    Returns the filename to use in subsequent /query calls.
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    save_path = UPLOAD_DIR / file.filename
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message" : f"'{file.filename}' uploaded successfully.",
        "pdf_name": file.filename,
    }


@app.post("/query", response_model=QueryResponse, tags=["RAG"])
def query_pdf(request: QueryRequest):
    """
    Ask a question about an uploaded PDF.
    The PDF must have been uploaded via POST /upload first.

    - Retrieves the 4 most relevant chunks from ChromaDB
    - Passes them to Gemini 1.5 Flash with a strict context-only prompt
    - Returns the answer and the source page numbers
    """
    pdf_path = UPLOAD_DIR / request.pdf_name

    if not pdf_path.exists():
        raise HTTPException(
            status_code = 404,
            detail      = f"PDF '{request.pdf_name}' not found. Upload it first via POST /upload.",
        )

    if not os.environ.get("GOOGLE_API_KEY"):
        raise HTTPException(
            status_code = 500,
            detail      = "GOOGLE_API_KEY environment variable is not set.",
        )

    try:
        result = get_answer(
            question = request.question,
            pdf_path = str(pdf_path),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RAG pipeline error: {str(e)}")

    return QueryResponse(
        question    = request.question,
        answer      = result["answer"],
        source_pages= result["source_pages"],
        pdf_name    = request.pdf_name,
    )
