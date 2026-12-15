from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path

from tree_sitter_language_pack import Feature, ProcessConfig, process

SUPPORTED_EXTENSIONS = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".java": "java",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".hpp": "cpp",
    ".go": "go",
    ".rs": "rust",
    ".rb": "ruby",
    ".php": "php",
    ".cs": "csharp",
    ".swift": "swift",
}

EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".tox",
}


@dataclass(frozen=True)
class CodeChunk:
    id: str
    path: str
    start_line: int
    end_line: int
    kind: str
    name: str
    text: str


def chunk_repository(root: str | Path) -> list[CodeChunk]:
    root = Path(root).resolve()
    chunks: list[CodeChunk] = []

    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix not in SUPPORTED_EXTENSIONS:
            continue
        if any(part in EXCLUDED_DIRS for part in path.relative_to(root).parts):
            continue

        chunks.extend(chunk_file(root, path))

    return chunks


def chunk_file(root: str | Path, path: str | Path) -> list[CodeChunk]:
    root = Path(root).resolve()
    path = Path(path)
    relative = path.relative_to(root).as_posix()
    source = path.read_text(encoding="utf-8", errors="replace")

    if path.suffix == ".py":
        return _chunk_python(relative, source)
    return _chunk_tree_sitter(relative, source, SUPPORTED_EXTENSIONS[path.suffix])


def _chunk_tree_sitter(
    relative: str, source: str, language: str, max_chunk_bytes: int = 1800
) -> list[CodeChunk]:
    result = process(
        source,
        ProcessConfig(
            language=language,
            chunk_max_size=max_chunk_bytes,
            features=[Feature.STRUCTURE],
        ),
    )
    chunks: list[CodeChunk] = []
    for index, chunk in enumerate(result.chunks):
        start_line = chunk.start_line + 1
        end_line = chunk.end_line + 1
        metadata = chunk.metadata
        symbols = metadata.symbols_defined if metadata is not None else []
        node_types = metadata.node_types if metadata is not None else []
        kind = _node_kind(node_types)
        name = symbols[0] if symbols else Path(relative).name
        chunks.append(
            CodeChunk(
                id=f"{relative}:{start_line}-{end_line}:{index}",
                path=relative,
                start_line=start_line,
                end_line=end_line,
                kind=kind,
                name=name,
                text=chunk.content,
            )
        )
    return chunks


def _node_kind(node_types: list[str]) -> str:
    for kind in ("function", "class", "method", "struct", "enum", "interface"):
        if any(kind in node_type for node_type in node_types):
            return kind
    return "code"


def _chunk_python(relative: str, source: str) -> list[CodeChunk]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return _chunk_module(relative, source)

    lines = source.splitlines(keepends=True)
    chunks: list[CodeChunk] = []

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        end_line = getattr(node, "end_lineno", node.lineno)
        text = "".join(lines[node.lineno - 1 : end_line])
        kind = "class" if isinstance(node, ast.ClassDef) else "function"
        chunks.append(
            CodeChunk(
                id=f"{relative}:{node.lineno}-{end_line}",
                path=relative,
                start_line=node.lineno,
                end_line=end_line,
                kind=kind,
                name=node.name,
                text=text,
            )
        )

    if not chunks:
        return _chunk_module(relative, source)
    return sorted(chunks, key=lambda chunk: (chunk.start_line, chunk.name))


def _chunk_module(relative: str, source: str, max_lines: int = 120) -> list[CodeChunk]:
    lines = source.splitlines(keepends=True)
    chunks: list[CodeChunk] = []

    for index in range(0, len(lines), max_lines):
        end = min(index + max_lines, len(lines))
        chunks.append(
            CodeChunk(
                id=f"{relative}:{index + 1}-{end}",
                path=relative,
                start_line=index + 1,
                end_line=end,
                kind="module",
                name=relative.rsplit("/", 1)[-1],
                text="".join(lines[index:end]),
            )
        )
    return chunks
