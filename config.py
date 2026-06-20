"""Central configuration for the RAG system.

All settings can be overridden with environment variables (see .env.example),
which makes it easy to switch models or storage paths without touching code.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # dotenv is optional
    pass


def _env(key: str, default: str) -> str:
    return os.environ.get(key, default)


def _env_int(key: str, default: int) -> int:
    try:
        return int(os.environ.get(key, default))
    except (TypeError, ValueError):
        return default


def _env_float(key: str, default: float) -> float:
    try:
        return float(os.environ.get(key, default))
    except (TypeError, ValueError):
        return default


@dataclass(frozen=True)
class Settings:
    # --- Ollama ---
    ollama_host: str = field(default_factory=lambda: _env("OLLAMA_HOST", "http://localhost:11434"))
    # Model used to generate answers. Pull it first: `ollama pull llama3.1`
    llm_model: str = field(default_factory=lambda: _env("LLM_MODEL", "llama3.1"))
    # Model used to embed text. Pull it first: `ollama pull nomic-embed-text`
    embed_model: str = field(default_factory=lambda: _env("EMBED_MODEL", "nomic-embed-text"))
    temperature: float = field(default_factory=lambda: _env_float("TEMPERATURE", 0.2))

    # --- Chunking ---
    chunk_size: int = field(default_factory=lambda: _env_int("CHUNK_SIZE", 1000))
    chunk_overlap: int = field(default_factory=lambda: _env_int("CHUNK_OVERLAP", 150))

    # --- Retrieval ---
    top_k: int = field(default_factory=lambda: _env_int("TOP_K", 4))

    # --- Storage ---
    persist_dir: Path = field(default_factory=lambda: Path(_env("PERSIST_DIR", "./storage")))
    collection_name: str = field(default_factory=lambda: _env("COLLECTION_NAME", "documents"))

    def __post_init__(self) -> None:
        self.persist_dir.mkdir(parents=True, exist_ok=True)


settings = Settings()
