from __future__ import annotations

import hashlib
from collections.abc import Sequence
from pathlib import Path

import chromadb

from .chunking import CodeChunk
from .embeddings import Embedder


class ChromaVectorStore:
    def __init__(
        self, path: str | Path | None, collection_name: str = "code_chunks"
    ) -> None:
        self.client = (
            chromadb.PersistentClient(path=str(path))
            if path is not None
            else chromadb.EphemeralClient()
        )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def replace_corpus(
        self,
        corpus_id: str,
        chunks: Sequence[CodeChunk],
        embedder: Embedder,
        batch_size: int = 64,
    ) -> int:
        self.collection.delete(where={"corpus_id": corpus_id})
        for start in range(0, len(chunks), batch_size):
            batch = chunks[start : start + batch_size]
            embeddings = embedder.embed([chunk.text for chunk in batch])
            self.collection.upsert(
                ids=[self._id(corpus_id, chunk.id) for chunk in batch],
                documents=[chunk.text for chunk in batch],
                metadatas=[
                    {
                        "corpus_id": corpus_id,
                        "chunk_id": chunk.id,
                        "path": chunk.path,
                        "start_line": chunk.start_line,
                        "end_line": chunk.end_line,
                        "kind": chunk.kind,
                        "name": chunk.name,
                    }
                    for chunk in batch
                ],
                embeddings=embeddings,
            )
        return len(chunks)

    def query(
        self,
        corpus_id: str,
        query: str,
        embedder: Embedder,
        top_k: int = 8,
    ) -> list[tuple[CodeChunk, float]]:
        count = self.collection.count()
        if count == 0:
            return []

        result = self.collection.query(
            query_embeddings=embedder.embed([query]),
            n_results=min(top_k, count),
            where={"corpus_id": corpus_id},
            include=["documents", "metadatas", "distances"],
        )
        ids = result["ids"][0]
        documents = result["documents"][0]
        metadatas = result["metadatas"][0]
        distances = result["distances"][0]
        matches: list[tuple[CodeChunk, float]] = []
        for chunk_id, document, metadata, distance in zip(
            ids, documents, metadatas, distances
        ):
            matches.append(
                (
                    CodeChunk(
                        id=metadata["chunk_id"],
                        path=metadata["path"],
                        start_line=metadata["start_line"],
                        end_line=metadata["end_line"],
                        kind=metadata["kind"],
                        name=metadata["name"],
                        text=document,
                    ),
                    1.0 - float(distance),
                )
            )
        return matches

    @staticmethod
    def _id(corpus_id: str, chunk_id: str) -> str:
        return hashlib.sha256(f"{corpus_id}\0{chunk_id}".encode()).hexdigest()
