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

## Retrieval CLI

Index a repository:

```bash
codebase-qa index /path/to/repository --output index.json
```

Retrieve the most relevant source chunks:

```bash
codebase-qa retrieve "How does authentication work?" --repository /path/to/repository
```

## Project Structure

- `src/` - application code
- `tests/` - automated tests
- `data/` - local corpus and evaluation inputs
- `eval/` - evaluation datasets and metric implementations
- `notebooks/` - experiments
- `WEEK1.md` - first implementation milestone
- `references.md` - source notes and reading list
