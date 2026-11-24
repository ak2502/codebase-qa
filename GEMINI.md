# Codebase Q&A

## Purpose
Build and evaluate a retrieval-augmented codebase question-answering system.

## Layout
- `src/` - application and package code
- `tests/` - automated tests
- `data/` - local corpus and evaluation inputs (gitignored)
- `notebooks/` - experiments
- `eval/` - evaluation datasets and metric implementations

## Development
- Create the environment with `uv venv --python 3.11`
- Activate it with `source .venv/bin/activate`
- Install dependencies with `uv pip install -e .`
- Run tests with `pytest`
- Format and lint with `ruff format .` and `ruff check .`

## Rules
- Do not modify evaluation metric code without asking first.
- Keep secrets in `.env`; never commit `.env`.
- Prefer small, tested changes and existing repository conventions.
