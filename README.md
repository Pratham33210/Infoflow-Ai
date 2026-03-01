# 🚀 InfoFlow AI — Hackathon Setup Guide

## What You're Running
- **LLM:** Mistral (via Ollama — 100% free, runs locally)
- **Embeddings:** all-MiniLM-L6-v2 (HuggingFace — free, fast)
- **Vector DB:** ChromaDB (local, no API key needed)
- **Frontend:** Streamlit

---

## ✅ Step 1 — Install Ollama

### Windows:
Download from → https://ollama.com/download

### Mac:
```bash
brew install ollama
```

### Linux:
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

---

## ✅ Step 2 — Pull the LLM Model

Open a terminal and run:
```bash
ollama pull mistral
```
> ⏳ This downloads ~4GB. Do this TONIGHT before the hackathon!

Then start Ollama:
```bash
ollama serve
```
> Keep this terminal open while using InfoFlow AI.

---

## ✅ Step 3 — Set Up the Project

```bash
# Go to project folder
cd infoflow-ai

# Create a virtual environment (recommended)
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```
> ⏳ First install takes ~5 minutes (downloading sentence-transformers etc.)

---

## ✅ Step 4 — Run the App

```bash
streamlit run app.py
```

Open your browser at: **http://localhost:8501**

---

## 🎯 Demo Flow for Hackathon

1. Open the app → show the clean dark UI
2. Upload 1-2 PDF/DOCX files via sidebar (HR policy, IT guide, etc.)
3. Click **"⚡ Ingest Documents"** — watch the chunk count update
4. Ask natural language questions:
   - *"What is the leave policy?"*
   - *"How do I raise an IT ticket?"*
   - *"Summarize the onboarding process"*
5. Show that answers include **source file citations**

---

## 🔧 Troubleshooting

| Problem | Fix |
|---|---|
| `OLLAMA OFFLINE` badge | Run `ollama serve` in a terminal |
| Slow first query | Normal — model loads into memory once, then fast |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again |
| App won't start | Make sure you're in the `infoflow-ai/` folder |

---

## 💡 Optional: Switch to a Different Model

Edit `rag_pipeline.py` line:
```python
OLLAMA_MODEL = "mistral"  # Change to "llama3", "phi3", "gemma2" etc.
```
Then pull it: `ollama pull llama3`

---

## 📁 Project Structure

```
infoflow-ai/
├── app.py              ← Streamlit UI
├── rag_pipeline.py     ← RAG logic (LangChain + ChromaDB + Ollama)
├── requirements.txt    ← Dependencies
├── README.md           ← This file
├── uploaded_docs/      ← Created automatically when you upload files
└── chroma_db/          ← Created automatically (vector database)
```

---

## 🏆 Key Points to Explain at Hackathon

- **RAG vs plain LLM:** Plain LLMs hallucinate. RAG grounds answers in YOUR documents.
- **No API costs:** Everything runs locally — no OpenAI bills.
- **Source citations:** Every answer references which document it came from.
- **Scalable:** Same architecture used by Amazon Q, Glean, and Guru in production.
