# Project References

## Layer 1: Codebase Q&A Application
- **LangGraph**: [Agentic RAG Tutorial](https://langchain-ai.github.io/langgraph). Guidance on retrieve-grade-rewrite-answer loops.
- **Sentence Transformers**: [Documentation](https://sbert.net/). Embeddings and cross-encoder reranking.
- **rank_bm25**: [Repository](https://github.com/dorianbrown/rank_bm25). Sparse retrieval for a hybrid search baseline.
- **tree-sitter**: [Documentation](https://tree-sitter.github.io). Code-aware chunking for functions and classes.
- **tree-sitter-language-pack**: [Documentation](https://docs.tree-sitter-language-pack.xberg.io). Python API for multi-language parsing and syntax-aware chunks.
- **Aider**: [Repo Map Write-up](https://aider.chat/docs/represent-build-context.html). Repository representation and context selection.
- **Ragas**: [arXiv:2309.15217](https://arxiv.org/pdf/2309.15217). Faithfulness, context recall, context precision, and answer relevancy.
- **BEIR**: Retrieval benchmark methodology and dataset design.
- **CodeSearchNet**: Code-retrieval benchmark methodology.
- **Langfuse**: [Documentation](https://langfuse.com/docs). Tracing LangGraph/LangChain and self-hosting with Docker.

## Layer 2: Inference Serving and Benchmarking
- **vLLM**: [Benchmark CLI Docs](https://docs.vllm.ai/en/v0.32.0/benchmarking/cli/). Usage and terminology for TTFT, ITL, and TPOT.
- **GuideLLM**: Recommended for production-level benchmarking and flexible workload patterns.
- **llama.cpp**: [Repository](https://github.com/ggml-org/llama.cpp). `llama-bench` and GGUF formats such as Q4_K_M and Q8_0.
- **vLLM quantization**: Compare AWQ, GPTQ, and FP8 against GGUF.
- **PagedAttention**: [Kwon et al., 2023](https://arxiv.org/abs/2309.06180). Core memory optimization for vLLM.

## Reading List & Methodology
- **Attention Is All You Need**: Foundational Transformer architecture.
- **Hugging Face Inference Guides**: Continuous batching and speculative decoding.
- **Methodology Tip**: Vary seeds/restart servers between benchmark runs to avoid prefix cache inflation.
- **Benchmark reporting**: Record duration, input and output token counts, TTFT, ITL, and TPOT explicitly.

## Evaluation Practice

Hand-label 50-100 questions with expected source files or spans. Use Ragas or an LLM judge only as a second signal.
