# Design

## Target

Redis is the initial target codebase because it has substantial C code, recognizable subsystems, and focused questions with verifiable source locations.

## Baseline Pipeline

```text
repository
  -> supported-source discovery
  -> code-aware chunking
  -> BM25 index
  -> top-k retrieval
  -> prompt/context assembly
  -> grounded answer
```

## Chunking

Python chunks use AST function and class boundaries. Other languages use bounded source-module chunks initially. Each chunk stores repository-relative path, start/end lines, kind, name, and text.

## Retrieval

Checkpoint 1 uses BM25. Later checkpoints add embeddings, hybrid fusion, and reranking one change at a time.

## Answer Contract

An answer must include:

- A natural-language response
- Repository-relative source files
- Line ranges
- The retrieved chunks used as evidence

## Backend Boundary

Generation is intentionally separate from retrieval. The baseline retrieves context first; a generation backend is then injected through a common interface.
