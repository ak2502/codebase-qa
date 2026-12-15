from collections.abc import Sequence

from codebase_qa.chunking import CodeChunk
from codebase_qa.vector_store import ChromaVectorStore


class StubEmbedder:
    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        return [
            [float("expire" in text), float("replication" in text), 1.0]
            for text in texts
        ]


def test_vector_store_retrieves_chunk_with_source_metadata() -> None:
    store = ChromaVectorStore(None)
    chunks = [
        CodeChunk(
            id="src/expire.c:1-4",
            path="src/expire.c",
            start_line=1,
            end_line=4,
            kind="function",
            name="expireKey",
            text="expire key after timeout",
        ),
        CodeChunk(
            id="src/replication.c:1-4",
            path="src/replication.c",
            start_line=1,
            end_line=4,
            kind="function",
            name="replicate",
            text="replication stream handling",
        ),
    ]
    embedder = StubEmbedder()

    assert store.replace_corpus("redis-test", chunks, embedder) == 2
    result = store.query("redis-test", "expire", embedder, top_k=1)

    assert result[0][0].path == "src/expire.c"
    assert result[0][0].start_line == 1
