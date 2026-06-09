"""
rag_engine.py  (fixed for LangChain 1.x)
-----------------------------------------
Uses the correct modern import paths.
Replace your existing rag_engine.py with this file entirely.
"""

import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser


# ── Constants (same values as your original chatbot) ─────────────────────────

CHUNK_SIZE    = 1000
CHUNK_OVERLAP = 200
CHROMA_DIR    = "./chroma_store"
EMBED_MODEL   = "models/embedding-001"
LLM_MODEL     = "gemini-1.5-flash"


# ── Build vector store ────────────────────────────────────────────────────────

def build_vectorstore(pdf_path: str) -> Chroma:
    loader  = PyPDFLoader(pdf_path)
    pages   = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size    = CHUNK_SIZE,
        chunk_overlap = CHUNK_OVERLAP,
    )
    chunks = splitter.split_documents(pages)

    embeddings = GoogleGenerativeAIEmbeddings(
        model          = EMBED_MODEL,
        google_api_key = os.environ["GOOGLE_API_KEY"],
    )

    vectorstore = Chroma.from_documents(
        documents         = chunks,
        embedding         = embeddings,
        persist_directory = CHROMA_DIR,
    )
    return vectorstore


# ── Prompt ────────────────────────────────────────────────────────────────────

PROMPT_TEMPLATE = """
You are a helpful assistant. Answer the question using ONLY the context below.
If the answer is not in the context, say "I could not find this in the document."

Context:
{context}

Question: {question}

Answer:
"""


# ── Main function called by FastAPI ──────────────────────────────────────────

def get_answer(question: str, pdf_path: str) -> dict:
    """
    Returns {"answer": str, "source_pages": list[int]}
    """
    vectorstore = build_vectorstore(pdf_path)
    retriever   = vectorstore.as_retriever(search_kwargs={"k": 4})

    prompt = PromptTemplate(
        template        = PROMPT_TEMPLATE,
        input_variables = ["context", "question"],
    )

    llm = ChatGoogleGenerativeAI(
        model          = LLM_MODEL,
        google_api_key = os.environ["GOOGLE_API_KEY"],
        temperature    = 0.2,
    )

    # Modern LCEL chain (replaces deprecated RetrievalQA)
    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    chain = (
        {
            "context" : retriever | format_docs,
            "question": RunnablePassthrough(),
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    # Get answer
    answer = chain.invoke(question)

    # Get source pages separately
    source_docs  = retriever.invoke(question)
    source_pages = sorted({
        doc.metadata.get("page", 0) + 1
        for doc in source_docs
    })

    return {
        "answer"      : answer,
        "source_pages": source_pages,
    }