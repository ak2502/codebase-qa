from pathlib import Path

from codebase_qa.chunking import chunk_file, chunk_repository


def test_python_chunking_uses_ast_boundaries(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    source.write_text(
        "def greet(name):\n"
        "    return f'Hello {name}'\n"
        "\n"
        "class Greeter:\n"
        "    def message(self):\n"
        "        return 'hi'\n",
        encoding="utf-8",
    )

    chunks = chunk_file(tmp_path, source)

    assert [chunk.kind for chunk in chunks].count("function") == 2
    assert [chunk.kind for chunk in chunks].count("class") == 1
    assert {chunk.name for chunk in chunks} == {"greet", "Greeter", "message"}


def test_repository_chunking_excludes_virtual_environments(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text("def main():\n    pass\n", encoding="utf-8")
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "ignored.py").write_text(
        "def ignored():\n    pass\n", encoding="utf-8"
    )

    chunks = chunk_repository(tmp_path)

    assert len(chunks) == 1
    assert chunks[0].path == "main.py"
