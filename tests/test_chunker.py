"""Smoke and interface tests for repository loading and code chunking stubs."""

from __future__ import annotations

from pathlib import Path

from copilot.config import SUPPORTED_EXTENSIONS, settings
from copilot.ingest.chunker import (
    CodeChunk,
    chunk_document,
    chunk_markdown_source,
    chunk_python_source,
    chunk_repository,
)
from copilot.ingest.loader import LoadedDocument, iter_repo_files, load_repository_files


def test_config_defaults() -> None:
    """Verify core configuration defaults and supported file extensions."""
    assert ".py" in SUPPORTED_EXTENSIONS
    assert ".md" in SUPPORTED_EXTENSIONS
    assert settings.default_top_k > 0


def test_loader_and_chunker_stubs(tmp_path: Path) -> None:
    """Verify ingestion and chunker dataclasses and stub functions import and run."""
    assert list(iter_repo_files(tmp_path)) == []
    assert load_repository_files(tmp_path) == []

    doc = LoadedDocument(path="example.py", content="def hello() -> None:\n    pass\n", extension=".py")
    chunk = CodeChunk(
        chunk_id="example.py::hello:1-2",
        path=doc.path,
        symbol_name="hello",
        start_line=1,
        end_line=2,
        content=doc.content,
    )
    assert chunk.symbol_name == "hello"
    assert chunk_python_source(doc.path, doc.content) == []
    assert chunk_markdown_source("README.md", "# Title\n") == []
    assert chunk_document(doc) == []
    assert chunk_repository([doc]) == []

