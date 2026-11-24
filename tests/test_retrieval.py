from codebase_qa.chunking import CodeChunk
from codebase_qa.retrieval import HybridRetriever, tokenize


def test_retriever_returns_matching_identifier_first() -> None:
    chunks = [
        CodeChunk(
            id="auth.py:1-3",
            path="auth.py",
            start_line=1,
            end_line=3,
            kind="function",
            name="verify_token",
            text="def verify_token(token):\n    return decode_token(token)\n",
        ),
        CodeChunk(
            id="database.py:1-3",
            path="database.py",
            start_line=1,
            end_line=3,
            kind="function",
            name="connect",
            text="def connect(database):\n    return database.open()\n",
        ),
    ]

    result = HybridRetriever(chunks).retrieve("verify_token", top_k=1)

    assert result[0][0].name == "verify_token"


def test_tokenizer_normalizes_code_identifiers() -> None:
    assert "verify" in tokenize("verify_token")
    assert "cache" in tokenize("cache-expiration")
