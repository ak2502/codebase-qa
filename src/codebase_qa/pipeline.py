from __future__ import annotations

from pathlib import Path

from .answer import Answer, AnswerGenerator, build_answer
from .chunking import CodeChunk
from .embeddings import Embedder
from .retrieval import HybridRetriever
from .vector_store import ChromaVectorStore


class CodebaseQA:
    def __init__(
        self,
        chunks: list[CodeChunk],
        generator: AnswerGenerator,
        vector_store: ChromaVectorStore | None = None,
        embedder: Embedder | None = None,
        corpus_id: str | None = None,
    ) -> None:
        if vector_store is not None and (embedder is None or corpus_id is None):
            raise ValueError("Dense retrieval requires an embedder and corpus_id")
        self.retriever = HybridRetriever(chunks)
        self.generator = generator
        self.vector_store = vector_store
        self.embedder = embedder
        self.corpus_id = corpus_id

    def ask(self, question: str, top_k: int = 8) -> Answer:
        dense_results = None
        if self.vector_store is not None and self.embedder is not None:
            dense_results = self.vector_store.query(
                self.corpus_id or "",
                question,
                self.embedder,
                top_k=top_k,
            )
        retrieved = self.retriever.retrieve(
            question,
            top_k=top_k,
            dense_results=dense_results,
        )
        evidence = [chunk for chunk, _ in retrieved]
        return build_answer(question, evidence, self.generator)


def corpus_identifier(repository: str | Path) -> str:
    return str(Path(repository).resolve())
