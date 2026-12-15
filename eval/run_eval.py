"""Run the labeled Redis retrieval benchmark and write an answer-review set."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from metrics import citation_metrics, retrieval_metrics

from codebase_qa.answer import answer_generator_from_environment, build_answer
from codebase_qa.chunking import CodeChunk, chunk_repository
from codebase_qa.embeddings import SentenceTransformerEmbedder
from codebase_qa.retrieval import HybridRetriever
from codebase_qa.vector_store import ChromaVectorStore


def _corpus_revision(repository: Path) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(repository), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip()


def _chunk_payload(chunk: CodeChunk, score: float) -> dict[str, Any]:
    return {
        "path": chunk.path,
        "start_line": chunk.start_line,
        "end_line": chunk.end_line,
        "kind": chunk.kind,
        "name": chunk.name,
        "score": float(score),
        "text": chunk.text,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=PROJECT_ROOT / "data/redis")
    parser.add_argument(
        "--dataset", type=Path, default=PROJECT_ROOT / "eval/redis_baseline.json"
    )
    parser.add_argument("--vector-dir", type=Path)
    parser.add_argument("--embedding-model")
    parser.add_argument(
        "--output",
        type=Path,
        help="Write the full report to this JSON file instead of stdout.",
    )
    return parser


def run_evaluation(args: argparse.Namespace) -> dict[str, Any]:
    if bool(args.vector_dir) != bool(args.embedding_model):
        raise ValueError("--vector-dir and --embedding-model must be supplied together")

    repository = args.repository.resolve()
    dataset: list[dict[str, Any]] = json.loads(args.dataset.read_text(encoding="utf-8"))
    chunks = chunk_repository(repository)
    retriever = HybridRetriever(chunks)
    vector_store = ChromaVectorStore(args.vector_dir) if args.vector_dir else None
    embedder = (
        SentenceTransformerEmbedder(args.embedding_model)
        if args.embedding_model
        else None
    )
    generator = answer_generator_from_environment()

    ranked_chunks: list[list[CodeChunk]] = []
    answer_texts: list[str] = []
    examples: list[dict[str, Any]] = []
    for item in dataset:
        dense_results = None
        if vector_store is not None and embedder is not None:
            dense_results = vector_store.query(
                str(repository),
                item["question"],
                embedder,
                top_k=10,
            )
        retrieved = retriever.retrieve(
            item["question"], top_k=10, dense_results=dense_results
        )
        evidence = [chunk for chunk, _ in retrieved]
        answer = build_answer(item["question"], evidence, generator)
        ranked_chunks.append(evidence)
        answer_texts.append(answer.text)

        contexts = [
            f"[{chunk.path}:{chunk.start_line}-{chunk.end_line}]\n{chunk.text}"
            for chunk in evidence
        ]
        examples.append(
            {
                # These four fields can be passed to an answer-quality evaluator.
                "question": item["question"],
                "answer": answer.text,
                "contexts": contexts,
                "reference": item["reference_answer"],
                "retrieved": [
                    _chunk_payload(chunk, score) for chunk, score in retrieved
                ],
                "expected_files": item["expected_files"],
                "expected_lines": item["expected_lines"],
                "difficulty": item["difficulty"],
                "human_review": {
                    "correct": None,
                    "grounded": None,
                    "complete": None,
                    "unsupported_claims": None,
                    "reviewer_notes": "",
                },
            }
        )

    return {
        "run": {
            "repository": str(repository),
            "repository_revision": _corpus_revision(repository),
            "dataset": str(args.dataset.resolve()),
            "question_count": len(dataset),
            "retrieval": "bm25+rrf+dense" if vector_store else "bm25",
            "top_k": 10,
            "answer_mode": (
                "openai-compatible" if os.getenv("CODEBASE_QA_MODEL") else "extractive"
            ),
        },
        "retrieval_metrics": retrieval_metrics(dataset, ranked_chunks, ks=(1, 5, 10)),
        "citation_metrics": citation_metrics(answer_texts, ranked_chunks),
        "examples": examples,
    }


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        report = run_evaluation(args)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        parser.error(str(error))

    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
        print(f"Wrote evaluation report to {args.output}")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
