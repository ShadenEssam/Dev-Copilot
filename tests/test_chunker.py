"""Tests for repository loading and AST/window code chunking."""

from __future__ import annotations

from pathlib import Path

from copilot.config import SUPPORTED_EXTENSIONS, settings
from copilot.ingest.chunker import (
    CodeChunk,
    chunk_document,
    chunk_markdown_source,
    chunk_python_source,
    chunk_repository,
    load_and_chunk_all,
)
from copilot.ingest.loader import LoadedDocument, iter_repo_files, load_repository_files


def test_config_defaults() -> None:
    """Verify core configuration defaults and supported file extensions."""
    assert ".py" in SUPPORTED_EXTENSIONS
    assert ".md" in SUPPORTED_EXTENSIONS
    assert settings.default_top_k > 0


def test_loader_empty_dir(tmp_path: Path) -> None:
    """Verify loader returns empty results on an empty directory."""
    assert list(iter_repo_files(tmp_path)) == []
    assert load_repository_files(tmp_path) == []


def test_chunk_python_functions_classes_and_methods() -> None:
    """Verify AST chunking creates chunks for top-level functions, classes, and methods."""
    source = (
        "def top_fn(x: int) -> int:\n"
        "    return x + 1\n"
        "\n"
        "class Greeter:\n"
        "    def __init__(self, name: str) -> None:\n"
        "        self.name = name\n"
        "\n"
        "    async def greet(self) -> str:\n"
        "        return f'Hi {self.name}'\n"
    )
    chunks = chunk_python_source("pkg/mod.py", source)

    assert [(c.symbol_name, c.kind, c.start_line, c.end_line) for c in chunks] == [
        ("top_fn", "function", 1, 2),
        ("Greeter", "class", 4, 9),
        ("Greeter.__init__", "method", 5, 6),
        ("Greeter.greet", "method", 8, 9),
    ]
    assert all(c.path == "pkg/mod.py" for c in chunks)
    assert chunks[0].text.startswith("def top_fn")
    assert chunks[0].content == chunks[0].text


def test_chunk_python_docstring_fallback_and_empty_skip() -> None:
    """Verify tiny docstring-only files produce one chunk and empty files produce none."""
    assert chunk_python_source("empty.py", "   \n\n  \n") == []

    tiny_doc = LoadedDocument(
        path="pkg/__init__.py",
        content='"""Package initialization."""\n',
        extension=".py",
    )
    chunks = chunk_document(tiny_doc)
    assert len(chunks) == 1
    assert chunks[0].kind == "docstring"
    assert chunks[0].start_line == 1
    assert chunks[0].end_line == 1
    assert "Package initialization." in chunks[0].text


def test_chunk_syntax_error_and_markdown_windows() -> None:
    """Verify unparseable Python and Markdown files fall back to ~40-line windows."""
    bad_py = "\n".join(f"def broken_{i}(:" for i in range(85))
    py_chunks = chunk_python_source("broken.py", bad_py)
    assert len(py_chunks) == 3
    assert [(c.start_line, c.end_line) for c in py_chunks] == [(1, 40), (41, 80), (81, 85)]

    md_lines = "\n".join(f"line {i}" for i in range(1, 51))
    md_chunks = chunk_markdown_source("README.md", md_lines)
    assert len(md_chunks) == 2
    assert [(c.kind, c.start_line, c.end_line) for c in md_chunks] == [
        ("markdown", 1, 40),
        ("markdown", 41, 50),
    ]


def test_chunk_repository_aggregates_documents() -> None:
    """Verify chunk_repository aggregates chunks across multiple LoadedDocuments."""
    docs = [
        LoadedDocument(path="a.py", content="def a() -> None:\n    pass\n", extension=".py"),
        LoadedDocument(path="README.md", content="# Docs\n\nDetails\n", extension=".md"),
    ]
    chunks = chunk_repository(docs)
    assert len(chunks) == 2
    assert isinstance(chunks[0], CodeChunk)
    assert [c.path for c in chunks] == ["a.py", "README.md"]


def test_load_and_chunk_all_sets_non_empty_repo(tmp_path: Path) -> None:
    """Verify load_and_chunk_all tags every chunk with its repository folder name."""
    repo_a = tmp_path / "alpha"
    repo_b = tmp_path / "beta"
    repo_a.mkdir()
    repo_b.mkdir()
    (repo_a / "mod.py").write_text("def foo() -> int:\n    return 1\n", encoding="utf-8")
    (repo_b / "README.md").write_text("# Beta\n\nOverview\n", encoding="utf-8")
    (tmp_path / ".gitkeep").write_text("", encoding="utf-8")

    chunks = load_and_chunk_all(tmp_path)
    assert len(chunks) == 2
    assert all(isinstance(c.repo, str) and bool(c.repo.strip()) for c in chunks)
    assert {c.repo for c in chunks} == {"alpha", "beta"}
