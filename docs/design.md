# Design

## Target

Redis is the initial target codebase because it has substantial C code, recognizable subsystems, and focused questions with verifiable source locations.

## Baseline Pipeline

```text
repository
  -> supported-source discovery
  -> syntax-aware chunking
  -> BM25 index + optional embedding/Chroma index
  -> reciprocal-rank fusion
  -> prompt/context assembly
  -> answer with source citations
```

## Chunking

Python chunks use AST function and class boundaries. Other supported languages use
tree-sitter-language-pack chunks bounded by syntax-aware code units and a byte limit.
Each chunk stores repository-relative path, start/end lines, kind, name, and text.

## Retrieval

BM25 is the sparse baseline. Optional sentence-transformers embeddings are persisted in
Chroma. When both retrievers are enabled, reciprocal-rank fusion combines their ranked
results. Reranking remains a later, separately measured experiment.

## Answer Contract

An answer must include:

- A natural-language response
- Repository-relative source files
- Line ranges
- The retrieved chunks used as evidence

Without a configured generation backend, the answer is deliberately extractive and
returns the highest-ranked excerpt instead of inventing a summary. An OpenAI-compatible
chat-completions backend can be configured through environment variables.

## Backend Boundary

Generation is intentionally separate from retrieval. The baseline retrieves context first; a generation backend is then injected through a common interface.
