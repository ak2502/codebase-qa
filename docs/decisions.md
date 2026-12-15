# Decisions

Record one entry per substantive implementation or experiment decision.

Template:

```text
Date:
Decision:
Expected result:
Observed result:
Evidence:
Follow-up:
```

## Redis corpus selection

Date: 2026-11-24

Decision: Use the Redis repository as the initial target codebase and pin recorded
experiment runs to a Git revision.

Expected result: The corpus provides recognizable C subsystems and source-verifiable
questions for the baseline retrieval workflow.

Observed result: Redis revision `f7c38e3` was cloned locally under `data/redis/` and
excluded from Git. Ten baseline questions and the required evaluation schema were
created.

Evidence: `eval/redis_baseline.json` contains 10 questions; the Redis clone exists
locally; the project smoke suite and Ruff checks pass.

Follow-up: Continue expanding the labeled dataset and add a repeatable retrieval
and answer-quality evaluation run.

## Checkpoint 1 baseline labels and C parser verification

Date: 2026-12-15

Decision: Pin the ten-question Redis baseline to revision
`f7c38e3973d4018ba290a4793b08c11cb2f7372f` and store one-based inclusive source
line spans as `{path, start_line, end_line}` objects in `expected_lines`.

Expected result: The baseline can support source-recall evaluation and grounded
manual answer review, and Tree-sitter can chunk the Redis C corpus in this
environment.

Observed result: All ten examples have reference answers, expected file paths, and
line spans. Tree-sitter processed 848 Redis `.c`/`.h` files into 11,127 chunks,
including 5,863 function chunks, without parser exceptions. The grammar cache was
created under the user's Library cache after explicit execution approval.

Evidence: `eval/redis_baseline.json`; `docs/eval-plan.md`; Redis source at the
pinned revision.

Follow-up: Expand and label the dataset to 50-100 questions; the ten-question
baseline alone does not complete that later evaluation milestone.

## 52-question Redis retrieval baseline

Date: 2026-12-15

Decision: Use line-span overlap as the retrieval relevance judgment and report
both query-level hit rate and gold-span recall at k=1, 5, and 10. Export answer
review records with question, answer, contexts, and reference fields.

Expected result: The evaluation run gives a reproducible sparse baseline and
creates a reviewable record for each answer without treating citation presence
as proof of factual grounding.

Observed result: On Redis revision
`f7c38e3973d4018ba290a4793b08c11cb2f7372f`, the 52-question BM25 run had query
hit rates 0.1154/0.2692/0.3846 and source-span recall 0.0800/0.1867/0.2667 at
k=1/5/10. All 520 parsed answer citations overlapped retrieved evidence. This
run used extractive answers; dense retrieval and Ragas were not run.

Evidence: `eval/redis_baseline.json`; `eval/metrics.py`; `eval/run_eval.py`;
the report was written to `/tmp/codebase-qa-eval-report.json` during the run.

Follow-up: Review the low recall cases, validate labels with a second reviewer,
and run dense retrieval and Ragas-based answer evaluation once those are
available and configured.
