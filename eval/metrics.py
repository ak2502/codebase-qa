"""Deterministic source-retrieval and citation inspection metrics."""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Any

from codebase_qa.chunking import CodeChunk

_CITATION = re.compile(
    r"(?P<path>[A-Za-z0-9_./-]+\.[A-Za-z0-9]+):"
    r"(?P<start>\d+)-(?P<end>\d+)"
)


def span_overlaps_chunk(span: dict[str, Any], chunk: CodeChunk) -> bool:
    """Return whether a labeled one-based source span intersects a chunk."""
    return (
        span["path"] == chunk.path
        and chunk.start_line <= span["end_line"]
        and span["start_line"] <= chunk.end_line
    )


def retrieval_metrics(
    dataset: Sequence[dict[str, Any]],
    ranked_chunks: Sequence[Sequence[CodeChunk]],
    ks: Sequence[int] = (1, 5, 10),
) -> dict[str, Any]:
    """Compute query hit rate and gold-span recall at each requested cutoff.

    A query is a hit when at least one expected source span overlaps a retrieved
    chunk. Span recall counts each labeled span once, regardless of how many
    overlapping chunks were retrieved.
    """
    if len(dataset) != len(ranked_chunks):
        raise ValueError("dataset and ranked_chunks must have the same length")
    if not dataset:
        raise ValueError("dataset must not be empty")

    total_spans = sum(len(item["expected_lines"]) for item in dataset)
    if total_spans == 0:
        raise ValueError("dataset must include at least one expected source span")

    by_k: dict[str, dict[str, float]] = {}
    misses: dict[str, list[str]] = {}
    for k in ks:
        if k < 1:
            raise ValueError("k values must be positive")
        query_hits = 0
        span_hits = 0
        missed_questions = []
        for item, chunks in zip(dataset, ranked_chunks):
            retrieved = chunks[:k]
            covered = [
                any(span_overlaps_chunk(span, chunk) for chunk in retrieved)
                for span in item["expected_lines"]
            ]
            if any(covered):
                query_hits += 1
            else:
                missed_questions.append(item["question"])
            span_hits += sum(covered)
        by_k[str(k)] = {
            "retrieval_recall": query_hits / len(dataset),
            "source_span_recall": span_hits / total_spans,
        }
        misses[str(k)] = missed_questions

    return {
        "question_count": len(dataset),
        "expected_span_count": total_spans,
        "at_k": by_k,
        "missed_questions": misses,
    }


def citation_metrics(
    answers: Sequence[str], ranked_chunks: Sequence[Sequence[CodeChunk]]
) -> dict[str, float | int]:
    """Measure citation presence and whether inline citations point to context.

    This does not measure factual support for the cited claim. It only checks
    whether the citation's path and line range overlap retrieved evidence.
    """
    if len(answers) != len(ranked_chunks):
        raise ValueError("answers and ranked_chunks must have the same length")
    if not answers:
        return {
            "answer_count": 0,
            "answers_with_citations": 0,
            "citation_rate": 0.0,
            "citation_count": 0,
            "citations_matching_context": 0,
            "citation_context_precision": 0.0,
        }

    parsed_count = 0
    answers_with_citations = 0
    matching_count = 0
    for answer, evidence in zip(answers, ranked_chunks):
        refs = list(_CITATION.finditer(answer))
        if refs:
            answers_with_citations += 1
        parsed_count += len(refs)
        for ref in refs:
            path = ref.group("path")
            start = int(ref.group("start"))
            end = int(ref.group("end"))
            if any(
                chunk.path == path
                and chunk.start_line <= end
                and start <= chunk.end_line
                for chunk in evidence
            ):
                matching_count += 1

    return {
        "answer_count": len(answers),
        "answers_with_citations": answers_with_citations,
        "citation_rate": answers_with_citations / len(answers),
        "citation_count": parsed_count,
        "citations_matching_context": matching_count,
        "citation_context_precision": (
            matching_count / parsed_count if parsed_count else 0.0
        ),
    }
