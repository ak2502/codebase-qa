# Week 1 Task List

## Goal

Build an inspectable codebase retrieval baseline and establish a hand-labeled evaluation dataset.

## Tasks

- [x] Choose a small public codebase for the baseline corpus.
- [x] Verify Tree-sitter grammar downloads and syntax-aware chunking against the Redis C corpus.
- [x] Chunk Python functions/classes and preserve source metadata for supported-language chunks.
- [x] Implement BM25 retrieval.
- [x] Add an injectable sentence-transformers embedder and Chroma vector store.
- [x] Combine sparse and dense retrieval with reciprocal-rank fusion.
- [ ] Add a cross-encoder reranker experiment.
- [ ] Implement the LangGraph retrieve-grade-rewrite-answer flow.
- [x] Add a cited-answer pipeline with extractive default and OpenAI-compatible generator.
- [x] Hand-label 10 baseline questions with expected source files/spans and reference answers.
- [x] Expand the set to 50-100 hand-labeled questions for the evaluation checkpoint.
- [x] Add `question`, `answer`, `contexts`, and `reference` fields to the evaluation schema.
- [x] Add baseline context-recall and answer-inspection metrics.
- [ ] Add Ragas faithfulness and relevancy metrics after the baseline is stable.
- [ ] Record a Langfuse trace for each end-to-end run.
- [ ] Add tests for parsing, chunk identity, retrieval, and fusion.
- [ ] Write README run instructions and an architecture diagram.

## Definition of Done

- One command indexes a repository.
- One command answers a question and reports retrieved source files.
- Answers preserve traceable source context.
- All retrieval configurations use the same hand-labeled dataset.
- Evaluation metric code is not changed without review.
