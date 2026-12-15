from __future__ import annotations

import argparse
import json
from pathlib import Path

from .answer import answer_generator_from_environment
from .chunking import CodeChunk, chunk_repository
from .embeddings import SentenceTransformerEmbedder
from .pipeline import CodebaseQA, corpus_identifier
from .retrieval import HybridRetriever
from .vector_store import ChromaVectorStore


def _positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("value must be greater than zero")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="codebase-qa")
    subcommands = parser.add_subparsers(dest="command", required=True)

    index = subcommands.add_parser("index", help="Index a repository")
    index.add_argument("repository", type=Path)
    index.add_argument("--output", type=Path, default=Path(".codebase-qa-index.json"))
    index.add_argument("--vector-dir", type=Path)
    index.add_argument("--embedding-model")

    retrieve = subcommands.add_parser("retrieve", help="Retrieve relevant code")
    retrieve.add_argument("query")
    retrieve.add_argument("--repository", type=Path, default=Path("."))
    retrieve.add_argument("--top-k", type=_positive_int, default=8)
    retrieve.add_argument("--vector-dir", type=Path)
    retrieve.add_argument("--embedding-model")
    retrieve.add_argument("--json", action="store_true", dest="as_json")

    answer = subcommands.add_parser("answer", help="Answer with source citations")
    answer.add_argument("question")
    answer.add_argument("--repository", type=Path, default=Path("."))
    answer.add_argument("--chunks-file", type=Path)
    answer.add_argument("--top-k", type=_positive_int, default=8)
    answer.add_argument("--vector-dir", type=Path)
    answer.add_argument("--embedding-model")
    return parser


def _chunks_from_payload(payload: list[dict[str, object]]) -> list[CodeChunk]:
    return [CodeChunk(**item) for item in payload]


def _load_chunks(path: Path) -> list[CodeChunk]:
    return _chunks_from_payload(json.loads(path.read_text(encoding="utf-8")))


def _save_chunks(path: Path, chunks: list[CodeChunk]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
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
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def main() -> None:
    args = build_parser().parse_args()

    if args.command == "index":
        if args.vector_dir and not args.embedding_model:
            raise SystemExit("--vector-dir requires --embedding-model")
        if args.embedding_model and not args.vector_dir:
            raise SystemExit("--embedding-model requires --vector-dir")
        chunks = chunk_repository(args.repository)
        _save_chunks(args.output, chunks)
        if args.embedding_model:
            embedder = SentenceTransformerEmbedder(args.embedding_model)
            store = ChromaVectorStore(args.vector_dir)
            store.replace_corpus(
                corpus_identifier(args.repository),
                chunks,
                embedder,
            )
        print(f"Indexed {len(chunks)} chunks from {args.repository} -> {args.output}")
        return

    if args.command == "answer":
        if args.vector_dir and not args.embedding_model:
            raise SystemExit("--vector-dir requires --embedding-model")
        if args.embedding_model and not args.vector_dir:
            raise SystemExit("--embedding-model requires --vector-dir")
        chunks = (
            _load_chunks(args.chunks_file)
            if args.chunks_file
            else chunk_repository(args.repository)
        )
        vector_store = None
        embedder = None
        if args.vector_dir:
            vector_store = ChromaVectorStore(args.vector_dir)
            embedder = SentenceTransformerEmbedder(args.embedding_model)
        service = CodebaseQA(
            chunks,
            answer_generator_from_environment(),
            vector_store=vector_store,
            embedder=embedder,
            corpus_id=corpus_identifier(args.repository),
        )
        result = service.ask(args.question, top_k=args.top_k)
        print(
            json.dumps(
                {
                    "answer": result.text,
                    "citations": [
                        {
                            "path": citation.path,
                            "start_line": citation.start_line,
                            "end_line": citation.end_line,
                        }
                        for citation in result.citations
                    ],
                    "evidence": [
                        {
                            "path": chunk.path,
                            "start_line": chunk.start_line,
                            "end_line": chunk.end_line,
                            "text": chunk.text,
                        }
                        for chunk in result.evidence
                    ],
                },
                indent=2,
            )
        )
        return

    if args.vector_dir and not args.embedding_model:
        raise SystemExit("--vector-dir requires --embedding-model")
    chunks = chunk_repository(args.repository)
    dense_results = None
    if args.vector_dir:
        dense_results = ChromaVectorStore(args.vector_dir).query(
            corpus_identifier(args.repository),
            args.query,
            SentenceTransformerEmbedder(args.embedding_model),
            top_k=args.top_k,
        )
    results = HybridRetriever(chunks).retrieve(
        args.query,
        top_k=args.top_k,
        dense_results=dense_results,
    )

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
