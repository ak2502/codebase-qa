from __future__ import annotations

import re

from rank_bm25 import BM25Okapi

from .chunking import CodeChunk

STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "can",
    "does",
    "do",
    "for",
    "from",
    "how",
    "in",
    "is",
    "it",
    "of",
    "on",
    "the",
    "this",
    "to",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
}


def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    normalized = []
    for token in tokens:
        if token.endswith("izers"):
            token = token[:-2]
        elif token.endswith("izer") or (token.endswith("s") and len(token) > 3):
            token = token[:-1]
        if token not in STOP_WORDS:
            normalized.append(token)
    return normalized


class HybridRetriever:
    def __init__(self, chunks: list[CodeChunk]) -> None:
        self.chunks = chunks
        tokenized = [tokenize(chunk.text + " " + chunk.name) for chunk in chunks]
        self.bm25 = BM25Okapi(tokenized) if chunks and any(tokenized) else None

    def retrieve(
        self,
        query: str,
        top_k: int = 8,
        dense_results: list[tuple[CodeChunk, float]] | None = None,
    ) -> list[tuple[CodeChunk, float]]:
        if not self.chunks:
            return []

        if self.bm25 is None:
            sparse_results = []
        else:
            query_terms = set(tokenize(query))
            scores = self.bm25.get_scores(list(query_terms))
            matched = []
            for chunk, score in zip(self.chunks, scores):
                chunk_terms = tokenize(chunk.text + " " + chunk.name)
                matched_terms = len(query_terms.intersection(chunk_terms))
                if matched_terms:
                    matched.append((chunk, float(score), matched_terms))
            matched.sort(key=lambda item: (item[1], item[2]), reverse=True)
            sparse_results = [(chunk, score) for chunk, score, _ in matched[:top_k]]

        if not dense_results:
            return sparse_results

        fused_scores: dict[str, float] = {}
        chunks_by_id: dict[str, CodeChunk] = {}
        for results in (sparse_results, dense_results):
            for rank, (chunk, _) in enumerate(results, start=1):
                chunks_by_id[chunk.id] = chunk
                fused_scores[chunk.id] = fused_scores.get(chunk.id, 0.0) + (
                    1 / (60 + rank)
                )
        ranked_ids = sorted(fused_scores, key=fused_scores.__getitem__, reverse=True)
        return [
            (chunks_by_id[chunk_id], fused_scores[chunk_id])
            for chunk_id in ranked_ids[:top_k]
        ]

    def context_for_prompt(self, query: str, top_k: int = 8) -> str:
        parts = []
        for chunk, score in self.retrieve(query, top_k):
            parts.append(
                f"[{chunk.path}:{chunk.start_line}-{chunk.end_line}] "
                f"{chunk.kind} {chunk.name}\n{chunk.text}"
            )
        return "\n\n".join(parts)
