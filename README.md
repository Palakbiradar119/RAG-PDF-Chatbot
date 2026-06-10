# 📄 RAG PDF Chatbot — Streamlit App + FastAPI REST API

> Upload any PDF and chat with it — get instant, source-cited answers using Retrieval-Augmented Generation. Available as a Streamlit app and a production REST API with Docker.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit)](https://rag-pdf-chatbot-ehjba5yqihuogckhwxltx4.streamlit.app)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?style=for-the-badge&logo=fastapi)](http://localhost:8000/docs)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker)](https://docker.com)

---

## Architecture

```
PDF Upload
    │
    ▼
PyPDFLoader → RecursiveCharacterTextSplitter
              (1000 tokens / 200 overlap)
    │
    ▼
Google Generative AI Embeddings (embedding-001)
    │
    ▼
ChromaDB (vector store — persisted on disk)
    │
    ▼
Retriever (top-4 most relevant chunks by cosine similarity)
    │
    ▼
Gemini 1.5 Flash — context-only prompt
    │
    ▼
Answer + Source page numbers
```

**Why 1000-token chunks with 200-token overlap?**
Larger chunks preserve more context per retrieval but reduce precision. Smaller chunks are more precise but may lose surrounding context. The 200-token overlap ensures sentences that span chunk boundaries are captured in both — critical for multi-page technical PDFs where context often bleeds across pages.

---

## Two ways to use this

### Option 1 — Streamlit app (interactive)
```bash
git clone https://github.com/pratikshabiradar19/RAG-PDF-Chatbot.git
cd RAG-PDF-Chatbot
pip install -r requirements.txt
# Add GOOGLE_API_KEY to .env
streamlit run app.py
```

### Option 2 — FastAPI REST API
```bash
uvicorn main:app --reload
# Swagger UI: http://localhost:8000/docs
```

### Option 3 — Docker container
```bash
docker build -t rag-pdf-api .
docker run -p 8000:8000 -e GOOGLE_API_KEY=your_key rag-pdf-api
# API live at http://localhost:8000
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check — returns 200 if live |
| `POST` | `/upload` | Upload a PDF file |
| `POST` | `/query` | Ask a question about uploaded PDF |
| `GET` | `/docs` | Auto-generated Swagger UI |

### Example API call

```bash
# Upload PDF
curl -X POST http://localhost:8000/upload -F "file=@document.pdf"

# Query it
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the main conclusion?", "pdf_name": "document.pdf"}'
```

**Response:**
```json
{
  "answer": "The document concludes that...",
  "source_pages": [3, 7, 12],
  "pdf_name": "document.pdf"
}
```

---

## Tech stack

| Layer | Technology |
|-------|-----------|
| API | FastAPI 0.115, Uvicorn |
| RAG | LangChain, RetrievalQA chain |
| Embeddings | Google Generative AI (embedding-001) |
| Vector DB | ChromaDB (disk-persisted) |
| LLM | Gemini 1.5 Flash |
| PDF parsing | PyPDF |
| Container | Docker (python:3.11-slim) |
| Frontend | Streamlit |

---

## Project structure

```
RAG-PDF-Chatbot/
├── app.py              # Streamlit UI
├── main.py             # FastAPI REST API layer
├── rag_engine.py       # Core RAG logic (shared by both interfaces)
├── Dockerfile          # Container definition
├── requirements.txt
└── .env.example
```

---

*Built by [Pratiksha Biradar](https://github.com/pratikshabiradar19) — Gen AI Engineer*
