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

`expected_lines` is a list of source spans, each with `path`, `start_line`, and
`end_line` (one-based, inclusive). The Redis baseline labels are grounded in Redis
revision `f7c38e3973d4018ba290a4793b08c11cb2f7372f`; see
`eval/redis_baseline.json`. Spans may overlap or sit within a larger syntax-aware
chunk, so evaluation should match source line ranges rather than chunk names.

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

## Baseline corpus parsing

Tree-sitter C/header chunking was run against the pinned Redis checkout using the
project's current discovery exclusions. It processed 848 `.c`/`.h` files into
11,127 chunks (5,863 classified as function chunks) with no parser exceptions.
Large C functions can be split into generic code chunks by the configured byte
limit, so their labeled source spans are line-based.
