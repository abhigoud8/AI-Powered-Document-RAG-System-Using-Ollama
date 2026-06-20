"""Streamlit chat UI for the RAG system.

Run with:  streamlit run app.py
Lets you upload documents, ingest them into the vector store, and chat with
your knowledge base. Answers stream token-by-token and show their sources.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st

from config import settings
from src.rag_engine import RagEngine

st.set_page_config(page_title="Document RAG · Ollama", page_icon="📚", layout="wide")


@st.cache_resource
def get_engine() -> RagEngine:
    return RagEngine()


engine = get_engine()

# --- Sidebar: ingestion & status ---
with st.sidebar:
    st.title("📚 Document RAG")
    st.caption(f"LLM: `{settings.llm_model}`  ·  Embeddings: `{settings.embed_model}`")

    st.subheader("Add documents")
    uploaded = st.file_uploader(
        "Upload PDF, DOCX, TXT, or MD",
        type=["pdf", "docx", "txt", "md"],
        accept_multiple_files=True,
    )
    if uploaded and st.button("Ingest uploaded files", type="primary"):
        with st.spinner("Chunking and embedding..."):
            total_added = 0
            with tempfile.TemporaryDirectory() as tmp:
                for file in uploaded:
                    tmp_path = Path(tmp) / file.name
                    tmp_path.write_bytes(file.getbuffer())
                    try:
                        total_added += engine.ingest_file(str(tmp_path), show_progress=False)
                    except Exception as exc:  # noqa: BLE001
                        st.error(f"{file.name}: {exc}")
        st.success(f"Added {total_added} new chunks.")

    st.divider()
    st.metric("Chunks indexed", engine.document_count())
    if st.button("Clear knowledge base"):
        engine.reset()
        st.success("Knowledge base cleared.")
        st.rerun()

# --- Main: chat ---
st.title("Chat with your documents")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Sources"):
                for s in msg["sources"]:
                    st.markdown(f"**{s['source']}** · similarity {s['score']:.2f}")
                    st.caption(s["preview"])

if prompt := st.chat_input("Ask a question about your documents..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        token_stream, chunks = engine.stream_query(prompt)
        answer = st.write_stream(token_stream)
        source_payload = [
            {
                "source": c.source,
                "score": c.score,
                "preview": (c.text[:240] + "…") if len(c.text) > 240 else c.text,
            }
            for c in chunks
        ]
        if source_payload:
            with st.expander("Sources"):
                for s in source_payload:
                    st.markdown(f"**{s['source']}** · similarity {s['score']:.2f}")
                    st.caption(s["preview"])

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "sources": source_payload}
    )
