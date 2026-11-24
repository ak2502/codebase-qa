# Codebase Q&A

A retrieval-augmented codebase question-answering project combining code-aware chunking, hybrid retrieval, reranking, and traceable answers.

## Setup

```bash
source .venv/bin/activate
uv pip install -e .
```

## Quality Checks

```bash
pytest
ruff format --check .
ruff check .
```

## Project Structure

- `src/` - application code
- `tests/` - automated tests
- `data/` - local corpus and evaluation inputs
- `eval/` - evaluation datasets and metric implementations
- `notebooks/` - experiments
- `WEEK1.md` - first implementation milestone
- `references.md` - source notes and reading list
