from pathlib import Path
from types import SimpleNamespace

from codebase_qa import chunking


def test_tree_sitter_chunks_keep_function_and_one_based_source_lines(
    tmp_path: Path, monkeypatch
) -> None:
    source = tmp_path / "expire.c"
    source.write_text("int expireKey(void) { return 1; }\n", encoding="utf-8")
    parser_result = SimpleNamespace(
        chunks=[
            SimpleNamespace(
                start_line=0,
                end_line=0,
                content="int expireKey(void) { return 1; }",
                metadata=SimpleNamespace(
                    symbols_defined=["expireKey"],
                    node_types=["function_definition"],
                ),
            )
        ]
    )
    monkeypatch.setattr(chunking, "process", lambda _source, _config: parser_result)

    chunks = chunking.chunk_file(tmp_path, source)

    assert len(chunks) == 1
    assert chunks[0].name == "expireKey"
    assert chunks[0].kind == "function"
    assert (chunks[0].start_line, chunks[0].end_line) == (1, 1)
