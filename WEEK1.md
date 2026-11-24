# Week 1 Task List

## Goal

Build an inspectable codebase retrieval baseline and establish a hand-labeled evaluation dataset.

## Tasks

- [ ] Choose a small public codebase for the baseline corpus.
- [x] Implement code-aware parsing for Python and bounded module chunking for other supported languages.
- [x] Chunk functions, classes, modules, and comments with source metadata.
- [x] Implement BM25 retrieval.
- [ ] Add sentence-transformers dense retrieval.
- [ ] Combine sparse and dense retrieval with a documented fusion method.
- [ ] Add a cross-encoder reranker experiment.
- [ ] Implement the LangGraph retrieve-grade-rewrite-answer flow.
- [ ] Create 50-100 hand-labeled questions.
- [ ] Record an expected source file or span for every question.
- [ ] Add `question`, `answer`, `contexts`, and `reference` fields to the evaluation schema.
- [ ] Add baseline context-recall and answer-inspection metrics.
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
