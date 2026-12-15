from collections.abc import Sequence

from codebase_qa.answer import build_answer
from codebase_qa.chunking import CodeChunk


class StubGenerator:
    def generate(self, question: str, evidence: Sequence[CodeChunk]) -> str:
        return f"Answer for {question} based on {len(evidence)} chunks."


def test_answer_includes_grounding_citations() -> None:
    chunk = CodeChunk(
        id="src/expire.c:10-15",
        path="src/expire.c",
        start_line=10,
        end_line=15,
        kind="function",
        name="expireIfNeeded",
        text="return key_is_expired;",
    )

    answer = build_answer("How does expiry work?", [chunk], StubGenerator())

    assert answer.text == "Answer for How does expiry work? based on 1 chunks."
    assert [
        (item.path, item.start_line, item.end_line) for item in answer.citations
    ] == [("src/expire.c", 10, 15)]
    assert answer.evidence == (chunk,)
