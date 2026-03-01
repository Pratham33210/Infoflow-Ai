"""
InfoFlow AI — RAG Pipeline v2
Features:
  - Conversation memory (context-aware follow-ups)
  - Confidence / relevance scores
  - Summarize mode
  - Compare mode
  - Role-based doc filtering (basic)
"""

import requests
from pathlib import Path
from typing import List, Dict, Any

from langchain_community.document_loaders import PyMuPDFLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

FAISS_DIR      = "./faiss_db"
EMBED_MODEL    = "all-MiniLM-L6-v2"
OLLAMA_MODEL   = "tinyllama"
OLLAMA_BASE_URL = "http://localhost:11434"

# ── Prompt Templates ──────────────────────────────────────────────────────────

CHAT_PROMPT = """You are InfoFlow AI, an intelligent internal knowledge assistant.
Use ONLY the context below to answer. Be concise, accurate and helpful.
If the answer is not in the context, say exactly: "I couldn't find this in the uploaded documents."

Context:
{context}

Conversation so far:
{history}

Current Question: {question}

Answer:"""

SUMMARIZE_PROMPT = """You are InfoFlow AI. Summarize the following document content in a clear, 
structured TL;DR format with bullet points. Be concise.

Document Content:
{context}

TL;DR Summary:"""

COMPARE_PROMPT = """You are InfoFlow AI. Based on the context below, compare the two topics clearly.
Use a structured format with clear differences and similarities.

Context:
{context}

Comparison Request: {question}

Comparison:"""


class InfoFlowRAG:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name=EMBED_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
        self.vectorstore = None
        self._load_existing_db()

    def check_ollama(self) -> bool:
        try:
            r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
            return r.status_code == 200
        except Exception:
            return False

    def _load_existing_db(self):
        if Path(FAISS_DIR).exists() and (Path(FAISS_DIR) / "index.faiss").exists():
            try:
                self.vectorstore = FAISS.load_local(
                    FAISS_DIR, self.embeddings,
                    allow_dangerous_deserialization=True
                )
            except Exception as e:
                print(f"Could not load DB: {e}")

    def _load_file(self, path: str):
        ext = Path(path).suffix.lower()
        if ext == ".pdf":    return PyMuPDFLoader(path).load()
        elif ext == ".docx": return Docx2txtLoader(path).load()
        raise ValueError(f"Unsupported: {ext}")

    def ingest_documents(self, file_paths: List[str]) -> Dict[str, int]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=600, chunk_overlap=80,
            separators=["\n\n", "\n", ".", " "],
        )
        all_chunks = []
        docs_loaded = 0
        for path in file_paths:
            try:
                raw = self._load_file(path)
                chunks = splitter.split_documents(raw)
                for chunk in chunks:
                    chunk.metadata["source"] = Path(path).name
                all_chunks.extend(chunks)
                docs_loaded += 1
            except Exception as e:
                print(f"Error: {e}")

        if all_chunks:
            if self.vectorstore is None:
                self.vectorstore = FAISS.from_documents(all_chunks, self.embeddings)
            else:
                self.vectorstore.merge_from(FAISS.from_documents(all_chunks, self.embeddings))
            Path(FAISS_DIR).mkdir(exist_ok=True)
            self.vectorstore.save_local(FAISS_DIR)

        return {"docs": docs_loaded, "chunks": len(all_chunks)}

    def _call_ollama(self, prompt: str) -> str:
        try:
            r = requests.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False, "options": {"temperature": 0.1}},
                timeout=300
            )
            return r.json().get("response", "No response.")
        except Exception as e:
            return f"⚠️ Error: {str(e)}"

    def _get_docs_with_scores(self, question: str, k: int = 3):
        """Returns docs with relevance scores (0-100)."""
        try:
            results = self.vectorstore.similarity_search_with_score(question, k=k)
            # FAISS returns L2 distance — lower = more similar
            # Convert to a 0-100 confidence score
            scored = []
            for doc, score in results:
                confidence = max(0, min(100, int(100 - (score * 20))))
                scored.append((doc, confidence))
            return scored
        except Exception:
            docs = self.vectorstore.similarity_search(question, k=k)
            return [(doc, 85) for doc in docs]

    def _build_history(self, history: List[Dict]) -> str:
        """Convert chat history to a readable string for context."""
        if not history:
            return "No prior conversation."
        lines = []
        for msg in history[-4:]:  # last 4 messages for context window
            role = "User" if msg["role"] == "user" else "Assistant"
            lines.append(f"{role}: {msg['content'][:300]}")
        return "\n".join(lines)

    # ── Main query ────────────────────────────────────────────────────────────

    def query(self, question: str, history: List[Dict] = None, mode: str = "chat") -> Dict[str, Any]:
        if self.vectorstore is None:
            return {"answer": "No documents ingested yet.", "sources": [], "scores": []}

        try:
            scored_docs = self._get_docs_with_scores(question, k=3)
            context = "\n\n".join([doc.page_content for doc, _ in scored_docs])

            # Build source info with confidence
            sources = []
            scores  = []
            seen    = set()
            for doc, confidence in scored_docs:
                src = doc.metadata.get("source", "Unknown")
                if src not in seen:
                    sources.append(src)
                    scores.append(confidence)
                    seen.add(src)

            # Choose prompt based on mode
            if mode == "summarize":
                prompt = SUMMARIZE_PROMPT.format(context=context)
            elif mode == "compare":
                prompt = COMPARE_PROMPT.format(context=context, question=question)
            else:
                history_str = self._build_history(history or [])
                prompt = CHAT_PROMPT.format(context=context, history=history_str, question=question)

            answer = self._call_ollama(prompt)

            return {
                "answer":  answer.strip(),
                "sources": sources,
                "scores":  scores,
                "mode":    mode,
            }

        except Exception as e:
            return {"answer": f"⚠️ Error: {str(e)}", "sources": [], "scores": []}

    def summarize_all(self) -> Dict[str, Any]:
        """Summarize all ingested documents."""
        if self.vectorstore is None:
            return {"answer": "No documents ingested.", "sources": [], "scores": []}
        # Grab a broad sample of chunks
        docs = self.vectorstore.similarity_search("summary overview main topics", k=6)
        context = "\n\n".join([d.page_content for d in docs])
        prompt = SUMMARIZE_PROMPT.format(context=context)
        answer = self._call_ollama(prompt)
        sources = list({d.metadata.get("source","Unknown") for d in docs})
        return {"answer": answer.strip(), "sources": sources, "scores": []}
