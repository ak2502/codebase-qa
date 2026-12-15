from __future__ import annotations

import json
import os
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol
from urllib.request import Request, urlopen

from dotenv import load_dotenv

from .chunking import CodeChunk


@dataclass(frozen=True)
class Citation:
    path: str
    start_line: int
    end_line: int


@dataclass(frozen=True)
class Answer:
    text: str
    citations: tuple[Citation, ...]
    evidence: tuple[CodeChunk, ...]


class AnswerGenerator(Protocol):
    def generate(self, question: str, evidence: Sequence[CodeChunk]) -> str:
        """Generate an answer grounded in the supplied code chunks."""


class EvidenceOnlyGenerator:
    def generate(self, question: str, evidence: Sequence[CodeChunk]) -> str:
        if not evidence:
            return "No relevant source code was retrieved for this question."
        locations = ", ".join(
            f"{chunk.path}:{chunk.start_line}-{chunk.end_line}" for chunk in evidence
        )
        excerpt = evidence[0].text.strip()
        return (
            f"Retrieved code relevant to “{question}” in {locations}. "
            f"The highest-ranked source excerpt is:\n\n{excerpt}"
        )


class OpenAICompatibleGenerator:
    def __init__(
        self,
        model: str,
        base_url: str = "http://localhost:11434/v1",
        api_key: str | None = None,
        timeout_seconds: float = 90,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout_seconds = timeout_seconds

    def generate(self, question: str, evidence: Sequence[CodeChunk]) -> str:
        context = "\n\n".join(
            f"[{chunk.path}:{chunk.start_line}-{chunk.end_line}]\n{chunk.text}"
            for chunk in evidence
        )
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Answer only from the provided source code. If evidence is "
                        "insufficient, say so. Cite claims with [path:start-end]."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Question:\n{question}\n\nSource code:\n{context}",
                },
            ],
            "temperature": 0,
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        request = Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode(),
            headers=headers,
            method="POST",
        )
        with urlopen(request, timeout=self.timeout_seconds) as response:
            result = json.loads(response.read())
        return result["choices"][0]["message"]["content"]


def answer_generator_from_environment() -> AnswerGenerator:
    load_dotenv()
    model = os.getenv("CODEBASE_QA_MODEL")
    if not model:
        return EvidenceOnlyGenerator()
    return OpenAICompatibleGenerator(
        model=model,
        base_url=os.getenv("CODEBASE_QA_BASE_URL", "http://localhost:11434/v1"),
        api_key=os.getenv("CODEBASE_QA_API_KEY"),
    )


def build_answer(
    question: str,
    evidence: Sequence[CodeChunk],
    generator: AnswerGenerator,
) -> Answer:
    citations = tuple(
        Citation(chunk.path, chunk.start_line, chunk.end_line) for chunk in evidence
    )
    return Answer(
        text=generator.generate(question, evidence),
        citations=citations,
        evidence=tuple(evidence),
    )
