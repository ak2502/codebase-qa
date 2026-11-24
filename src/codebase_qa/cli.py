from __future__ import annotations

import argparse
import json
from pathlib import Path

from .chunking import chunk_repository
from .retrieval import HybridRetriever


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="codebase-qa")
    subcommands = parser.add_subparsers(dest="command", required=True)

    index = subcommands.add_parser("index", help="Index a repository")
    index.add_argument("repository", type=Path)
    index.add_argument("--output", type=Path, default=Path(".codebase-qa-index.json"))

    retrieve = subcommands.add_parser("retrieve", help="Retrieve relevant code")
    retrieve.add_argument("query")
    retrieve.add_argument("--repository", type=Path, default=Path("."))
    retrieve.add_argument("--top-k", type=int, default=8)
    retrieve.add_argument("--json", action="store_true", dest="as_json")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.command == "index":
        chunks = chunk_repository(args.repository)
        payload = [
            {
                "id": chunk.id,
                "path": chunk.path,
                "start_line": chunk.start_line,
                "end_line": chunk.end_line,
                "kind": chunk.kind,
                "name": chunk.name,
                "text": chunk.text,
            }
            for chunk in chunks
        ]
        args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"Indexed {len(chunks)} chunks from {args.repository} -> {args.output}")
        return

    chunks = chunk_repository(args.repository)
    retriever = HybridRetriever(chunks)
    results = retriever.retrieve(args.query, top_k=args.top_k)

    if args.as_json:
        payload = [
            {
                "path": chunk.path,
                "start_line": chunk.start_line,
                "end_line": chunk.end_line,
                "kind": chunk.kind,
                "name": chunk.name,
                "score": float(score),
                "text": chunk.text,
            }
            for chunk, score in results
        ]
        print(json.dumps(payload, indent=2))
        return

    for chunk, score in results:
        print(
            f"{chunk.path}:{chunk.start_line}-{chunk.end_line} "
            f"{chunk.kind} {chunk.name} [{score:.4f}]"
        )


if __name__ == "__main__":
    main()
