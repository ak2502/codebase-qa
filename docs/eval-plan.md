# Evaluation Plan

## Target Dataset

Use 50-100 hand-labeled Redis questions against a pinned corpus revision. The
current baseline contains 52 examples.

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

The primary query-level metric is retrieval recall at k: a question counts as a
hit when at least one expected source span overlaps any retrieved chunk in the
first k results. Source-span recall is reported alongside it and counts the
fraction of all expected spans covered by at least one of the first k chunks.

```text
retrieval_recall@k = questions with any expected span hit / total questions

source_span_recall@k = expected spans hit / total expected spans
```

`eval/run_eval.py` reports both metrics at k=1, 5, and 10. It also reports the
rate of answers containing a source citation and citation-location precision
against retrieved contexts. Citation-location precision only verifies path and
line overlap; it is not a measure of factual support or faithfulness.

## Answer Quality

The evaluation report includes `question`, `answer`, `contexts`, and `reference`
fields plus blank human-review fields for correctness, groundedness,
completeness, and unsupported claims. Use manual review for these judgments. The
record shape can be exported to an answer-quality evaluator; Ragas is not run by
the current harness, and any judge should remain a secondary signal.

Run the sparse baseline with:

```bash
.venv/bin/python eval/run_eval.py --output /tmp/redis-evaluation.json
```

The default answer generator is extractive unless `CODEBASE_QA_MODEL` is set.
Dense retrieval can be included by supplying both `--vector-dir` and
`--embedding-model`, using a vector index created for the same repository path.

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

## BM25 baseline run

The first full run used Redis revision `f7c38e3973d4018ba290a4793b08c11cb2f7372f`,
52 questions, the extractive answer generator, BM25 retrieval, and top-k 10.
Query-level retrieval recall was 0.1154 at k=1, 0.2692 at k=5, and 0.3846 at
k=10. Source-span recall was 0.0800, 0.1867, and 0.2667, respectively. All
520 parsed answer citations overlapped retrieved evidence; this is expected for
the extractive answer format and does not establish claim faithfulness. Dense
retrieval and Ragas metrics were not included in this run.
