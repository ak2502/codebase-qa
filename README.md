# Codebase Q&A

A retrieval-augmented codebase question-answering project combining code-aware chunking, hybrid retrieval, reranking, and traceable answers.

## Setup

```bash
source .venv/bin/activate
uv pip install .
```

After changing package code, reinstall with `uv pip install .` so the console script
uses the updated package.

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

Build a dense vector index and answer with citations:

```bash
codebase-qa index data/redis \
  --output .codebase-qa/redis-chunks.json \
  --vector-dir .codebase-qa/redis-vectors \
  --embedding-model sentence-transformers/all-MiniLM-L6-v2

codebase-qa answer "How does Redis expire a key?" \
  --repository data/redis \
  --chunks-file .codebase-qa/redis-chunks.json \
  --vector-dir .codebase-qa/redis-vectors \
  --embedding-model sentence-transformers/all-MiniLM-L6-v2
```

By default, answers are extractive: they include the highest-ranked source excerpt and
its citations. To use a local or hosted OpenAI-compatible chat-completions endpoint,
set `CODEBASE_QA_MODEL`, `CODEBASE_QA_BASE_URL`, and optionally `CODEBASE_QA_API_KEY`.
For example, Ollama commonly exposes `http://localhost:11434/v1`.

## Project Structure

- `src/` - application code
- `tests/` - automated tests
- `data/` - local corpus and evaluation inputs
- `eval/` - evaluation datasets and metric implementations
- `notebooks/` - experiments
- `WEEK1.md` - first implementation milestone
- `references.md` - source notes and reading list
- `AGENT.md` - repository context and agent rules
- `docs/` - design, evaluation, and decision records

## Initial Corpus

Redis is the target codebase for the baseline. The corpus is cloned locally under
`data/redis/` and is gitignored.
