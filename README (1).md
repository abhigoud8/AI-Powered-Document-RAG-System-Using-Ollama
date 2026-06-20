# 📚 Document RAG System (Ollama)

A fully local **Retrieval-Augmented Generation** system. Drop in your PDFs, Word
docs, or text files, and ask questions about them in natural language. Answers
are grounded in *your* documents and cite the source files they came from — no
API keys, no data leaving your machine.

Everything runs on [Ollama](https://ollama.com): a local LLM for generation and
a local embedding model for retrieval.

---

## How it works

```
                    ┌─────────────────── INGESTION ───────────────────┐
  PDF / DOCX / TXT  │  load → chunk → embed (Ollama) → store (Chroma)  │
                    └──────────────────────────────────────────────────┘
                                            │
                                            ▼
                    ┌──────────────────── QUERY ──────────────────────┐
   "What is X?"  →  │ embed question → similarity search (top-k) →     │
                    │ build grounded prompt → generate (Ollama) →      │
                    │ answer + cited sources                           │
                    └──────────────────────────────────────────────────┘
```

The core idea of RAG: instead of asking the model to answer from memory (where
it can hallucinate), you **retrieve** the most relevant passages from your own
documents and ask the model to answer *only* from those. The system prompt
enforces this and requires the model to admit when the context doesn't cover the
question.

---

## Project structure

```
rag-document-system/
├── config.py              # central settings (env-overridable)
├── src/
│   ├── document_loader.py  # PDF / DOCX / TXT / MD → text
│   ├── chunker.py          # recursive, overlap-aware text splitting
│   ├── embeddings.py       # Ollama embeddings (with retry)
│   ├── vector_store.py     # ChromaDB persistence + similarity search
│   └── rag_engine.py       # retrieve + generate pipeline
├── app.py                 # Streamlit chat UI
├── cli.py                 # command-line interface
├── requirements.txt
└── .env.example
```

Each module does one job and is independently testable, so you can swap the
vector store, embedder, or interface without touching the rest.

---

## Setup

### 1. Install Ollama and pull the models

Install Ollama from [ollama.com](https://ollama.com), then:

```bash
ollama pull llama3.1            # generation model
ollama pull nomic-embed-text    # embedding model
```

Make sure the Ollama server is running (`ollama serve`, or it starts
automatically with the desktop app).

> Smaller machine? Swap `llama3.1` for `llama3.2:3b` or `phi3` in your `.env`.

### 2. Install Python dependencies

```bash
cd rag-document-system
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. (Optional) configure

```bash
cp .env.example .env   # then edit models, chunk size, top_k, etc.
```

---

## Usage

### Web UI (recommended)

```bash
streamlit run app.py
```

Upload documents in the sidebar, click **Ingest**, then chat. Answers stream in
and each one shows the sources it used.

### Command line

```bash
# Ingest a folder or a single file
python cli.py ingest ./docs
python cli.py ingest report.pdf

# Ask one question
python cli.py ask "What were the key findings?"

# Interactive session
python cli.py chat

# Utilities
python cli.py status     # how many chunks are indexed
python cli.py reset      # wipe the knowledge base
```

---

## Configuration reference

| Variable          | Default            | Description                                  |
|-------------------|--------------------|----------------------------------------------|
| `LLM_MODEL`       | `llama3.1`         | Ollama model used to generate answers        |
| `EMBED_MODEL`     | `nomic-embed-text` | Ollama model used to embed text              |
| `TEMPERATURE`     | `0.2`              | Lower = more factual / deterministic         |
| `CHUNK_SIZE`      | `1000`             | Max characters per chunk                     |
| `CHUNK_OVERLAP`   | `150`              | Characters shared between adjacent chunks    |
| `TOP_K`           | `4`                | Number of chunks retrieved per question      |
| `PERSIST_DIR`     | `./storage`        | Where ChromaDB persists the index            |
| `COLLECTION_NAME` | `documents`        | ChromaDB collection name                     |

---

## Design notes

- **Idempotent ingestion.** Each chunk gets a content hash as its ID, so
  re-ingesting the same file adds nothing new instead of creating duplicates.
- **Cosine similarity.** The Chroma collection is configured for cosine distance;
  retrieved chunks expose a `score` in `[0, 1]` for readable relevance display.
- **Grounded prompting.** The model is instructed to answer only from retrieved
  context and to cite source filenames, which is what makes answers trustworthy.
- **Streaming.** Both the UI and CLI stream tokens for responsiveness.

## Extending it

A few natural next steps if you want to take it further:

- Add a **reranker** (e.g. a cross-encoder) between retrieval and generation to
  sharpen relevance.
- Store **page numbers / sections** in metadata for more precise citations.
- Add **hybrid search** (keyword BM25 + vector) for better recall on exact terms.
- Expose a **FastAPI** endpoint to serve the engine as a microservice.

---

## Requirements

- Python 3.10+
- Ollama running locally
- ~4–8 GB RAM for the default models (more comfortable with 16 GB)
