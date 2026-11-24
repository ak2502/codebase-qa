from __future__ import annotations

from rank_bm25 import BM25Okapi

from .chunking import CodeChunk


def tokenize(text: str) -> list[str]:
    return [
        token
        for token in (
            text.replace("_", " ")
            .replace(".", " ")
            .replace("/", " ")
            .replace("-", " ")
            .lower()
            .split()
        )
        if token
    ]


class HybridRetriever:
    def __init__(self, chunks: list[CodeChunk]) -> None:
        self.chunks = chunks
        tokenized = [tokenize(chunk.text + " " + chunk.name) for chunk in chunks]
        self.bm25 = BM25Okapi(tokenized) if chunks and any(tokenized) else None

    def retrieve(self, query: str, top_k: int = 8) -> list[tuple[CodeChunk, float]]:
        if not self.chunks:
            return []

        if self.bm25 is None:
            ranked = [(chunk, 0.0) for chunk in self.chunks[:top_k]]
            return ranked

        scores = self.bm25.get_scores(tokenize(query))
        scored = list(zip(self.chunks, scores))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k]

    def context_for_prompt(self, query: str, top_k: int = 8) -> str:
        parts = []
        for chunk, score in self.retrieve(query, top_k):
            parts.append(
                f"[{chunk.path}:{chunk.start_line}-{chunk.end_line}] "
                f"{chunk.kind} {chunk.name}\n{chunk.text}"
            )
        return "\n\n".join(parts)
