# Agent Context

## Purpose

Build and evaluate a codebase question-answering system. The initial target corpus is Redis.

## Repository Layout

- `src/codebase_qa/` - indexing, retrieval, serving adapters, and CLI code
- `tests/` - automated tests
- `data/` - local target repositories and evaluation corpora (gitignored)
- `eval/` - evaluation datasets and metric implementations
- `docs/` - design, evaluation, and decision records
- `notebooks/` - exploratory analysis

## Commands

```bash
source .venv/bin/activate
uv pip install -e .
pytest
ruff format --check .
ruff check .
codebase-qa index /path/to/repository
codebase-qa retrieve "How does key expiration work?" --repository /path/to/repository
```

## Rules

- Commit before each implementation run.
- Keep evaluation metric code and benchmark methodology under review.
- Do not change metric or benchmark code silently.
- Use official documentation for unfamiliar APIs.
- Preserve source file and line attribution in every answer.
- Do not commit secrets or local corpora.
- Log experiment expectations and outcomes in `docs/decisions.md`.

## Architecture

The baseline pipeline is:

1. Discover supported source files.
2. Chunk Python with AST boundaries; use bounded module chunks elsewhere.
3. Index sparse BM25 retrieval and source metadata.
4. Retrieve a top-k candidate set.
5. Ground an answer in the cited chunks.

Later checkpoints may add embeddings, reranking, LangGraph, Langfuse, and serving backends.
