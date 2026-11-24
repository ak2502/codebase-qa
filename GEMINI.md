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
- **Strict Methodology**: Reset caches/restart servers between benchmark runs to avoid prefix cache bias.
- **Evaluation First**: All retrieval changes must be backed by Ragas metrics (Faithfulness, Context Recall).

## Roadmap
1. **Research & Design**: Formalize RAG agent flow with LangGraph and Tree-sitter parsing.
2. **Indexing**: Implement hybrid search (BM25 + Embeddings) with code-aware chunking.
3. **Agentic RAG**: Build the LangGraph pipeline (Retrieve -> Grade -> Rewrite -> Answer).
4. **Evaluation Harness**: Integrate Ragas and hand-label 50-100 gold-standard Q&A pairs.
5. **Inference Benchmarking**: Set up vLLM/llama.cpp benchmark suite with GuideLLM.
6. **Tracing & Optimization**: Integrate Langfuse for full-stack observability.
