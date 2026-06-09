# RAG PDF Chatbot — REST API

A production-style REST API for querying PDF documents using Retrieval-Augmented Generation (RAG).  
Built with **FastAPI**, **LangChain**, **ChromaDB**, and **Google Gemini** — containerized with Docker.

> **Live Streamlit demo:** [rag-pdf-chatbot.streamlit.app](https://rag-pdf-chatbot-ehjba5yqihuogckhwxltx4.streamlit.app)  
> **GitHub (original Streamlit version):** [RAG-PDF-Chatbot](https://github.com/pratikshabiradar19/RAG-PDF-Chatbot)

---

## Architecture

```
PDF file
   │
   ▼
PyPDFLoader → RecursiveCharacterTextSplitter (1000 tokens / 200 overlap)
   │
   ▼
Google Generative AI Embeddings → ChromaDB (vector store, persisted on disk)
   │
   ▼
FastAPI POST /query → RetrievalQA chain (top-4 chunks) → Gemini 1.5 Flash
   │
   ▼
JSON response: { answer, source_pages }
```

---

## Endpoints

| Method | Endpoint  | Description                          |
|--------|-----------|--------------------------------------|
| GET    | /health   | Health check — returns 200 if live   |
| POST   | /upload   | Upload a PDF file                    |
| POST   | /query    | Ask a question about an uploaded PDF |
| GET    | /docs     | Auto-generated Swagger UI            |

---

## Run locally (without Docker)

```bash
# 1. Clone and enter the repo
git clone https://github.com/pratikshabiradar19/RAG-PDF-Chatbot.git
cd RAG-PDF-Chatbot

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set your API key
cp .env.example .env
# Edit .env and paste your GOOGLE_API_KEY

# 5. Start the API
uvicorn main:app --reload

# 6. Open Swagger UI
# http://localhost:8000/docs
```

---

## Run with Docker

```bash
# Build the image
docker build -t rag-pdf-api .

# Run the container
docker run -p 8000:8000 -e GOOGLE_API_KEY=your_key_here rag-pdf-api

# API is now live at http://localhost:8000
# Swagger UI at  http://localhost:8000/docs
```

---

## Example API call

```bash
# Step 1 — Upload your PDF
curl -X POST http://localhost:8000/upload \
  -F "file=@your_document.pdf"

# Step 2 — Ask a question
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the main conclusion of this document?",
    "pdf_name": "your_document.pdf"
  }'
```

**Response:**
```json
{
  "question": "What is the main conclusion of this document?",
  "answer": "The document concludes that...",
  "source_pages": [3, 7, 12],
  "pdf_name": "your_document.pdf"
}
```

---

## Tech stack

| Layer       | Technology                         |
|-------------|------------------------------------|
| API         | FastAPI 0.115, Uvicorn             |
| RAG         | LangChain 0.3, RetrievalQA chain   |
| Embeddings  | Google Generative AI (embedding-001)|
| Vector DB   | ChromaDB 0.5 (disk-persisted)      |
| LLM         | Gemini 1.5 Flash                   |
| PDF parsing | PyPDF                              |
| Container   | Docker (python:3.11-slim)          |

---

## What changed vs the Streamlit version

The original app was built as a Streamlit prototype. This version extracts the RAG logic into a standalone `rag_engine.py` module and wraps it with a FastAPI REST interface — making it callable from any frontend, mobile app, or backend service.

The chunking strategy (1000 tokens, 200 overlap), embedding model, and retrieval parameters are unchanged from the original.
