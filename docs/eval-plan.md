# Evaluation Plan

## Target Dataset

Start with 10 Redis questions against a pinned corpus revision. Expand to 50-100 hand-labeled questions after the baseline is stable.

## Required Fields

Each example contains:

- `question`
- `reference_answer`
- `expected_files`
- `expected_lines`
- `difficulty`

## Retrieval Metrics

The primary baseline metric is recall at k:

```text
retrieval_recall@k =
  questions with at least one expected chunk retrieved /
  total questions
```

Report recall@1, recall@5, and recall@10 once a ranked result API exists.

## Answer Quality

Use manual review for correctness and groundedness. Add an LLM judge only as a secondary signal. Judge the presence of hallucinations and unsupported claims.

## Reproducibility

Record:

- Redis commit revision
- Chunking configuration
- Index configuration
- Retrieval configuration
- Random seeds
- Model and model revision
- Prompt revision
