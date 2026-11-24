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

Follow-up: Add reference answers and expected source files/line ranges as the
Checkpoint 1 and 2 labeling work proceeds.
