"""Command-line interface for the RAG system.

Examples:
    python cli.py ingest ./docs            # ingest a folder
    python cli.py ingest report.pdf        # ingest a single file
    python cli.py ask "What is the refund policy?"
    python cli.py chat                     # interactive session
    python cli.py status                   # how many chunks are indexed
    python cli.py reset                    # wipe the knowledge base
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.rag_engine import RagEngine


def _print_sources(answer) -> None:
    if not answer.sources:
        return
    print("\nSources:")
    for c in answer.sources:
        print(f"  • {c.source}  (similarity {c.score:.2f})")


def cmd_ingest(engine: RagEngine, target: str) -> None:
    path = Path(target)
    if path.is_dir():
        added = engine.ingest_directory(target)
    elif path.is_file():
        added = engine.ingest_file(target)
    else:
        print(f"Not found: {target}", file=sys.stderr)
        sys.exit(1)
    print(f"Done. Added {added} new chunks. Total indexed: {engine.document_count()}")


def cmd_ask(engine: RagEngine, question: str) -> None:
    answer = engine.query(question)
    print("\n" + answer.answer)
    _print_sources(answer)


def cmd_chat(engine: RagEngine) -> None:
    print("Interactive RAG chat. Type 'exit' or Ctrl-C to quit.\n")
    try:
        while True:
            question = input("you › ").strip()
            if question.lower() in {"exit", "quit"}:
                break
            if not question:
                continue
            tokens, chunks = engine.stream_query(question)
            print("bot › ", end="", flush=True)
            for tok in tokens:
                print(tok, end="", flush=True)
            print()
            if chunks:
                names = ", ".join(sorted({c.source for c in chunks}))
                print(f"      (sources: {names})\n")
    except (KeyboardInterrupt, EOFError):
        print("\nbye")


def cmd_status(engine: RagEngine) -> None:
    print(f"Chunks indexed: {engine.document_count()}")


def cmd_reset(engine: RagEngine) -> None:
    engine.reset()
    print("Knowledge base cleared.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Document RAG system powered by Ollama")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ingest = sub.add_parser("ingest", help="Ingest a file or directory")
    p_ingest.add_argument("target", help="Path to a file or directory")

    p_ask = sub.add_parser("ask", help="Ask a single question")
    p_ask.add_argument("question", help="Your question (quote it)")

    sub.add_parser("chat", help="Interactive chat session")
    sub.add_parser("status", help="Show index status")
    sub.add_parser("reset", help="Clear the knowledge base")

    args = parser.parse_args()
    engine = RagEngine()

    dispatch = {
        "ingest": lambda: cmd_ingest(engine, args.target),
        "ask": lambda: cmd_ask(engine, args.question),
        "chat": lambda: cmd_chat(engine),
        "status": lambda: cmd_status(engine),
        "reset": lambda: cmd_reset(engine),
    }
    dispatch[args.command]()


if __name__ == "__main__":
    main()
