"""Code and documentation chunker splitting files per function/class with line metadata."""

from __future__ import annotations

from dataclasses import dataclass

from copilot.ingest.loader import LoadedDocument


@dataclass(frozen=True, slots=True)
class CodeChunk:
    """A semantic unit of source code or documentation with location metadata."""

    chunk_id: str
    path: str
    symbol_name: str | None
    start_line: int
    end_line: int
    content: str


def chunk_python_source(path: str, source: str) -> list[CodeChunk]:
    """Split Python source into per-function and per-class chunks using the ast module."""
    # TODO: Parse `source` with `ast.parse`, extract FunctionDef/AsyncFunctionDef/ClassDef spans,
    #       and attach path, symbol_name, start_line, and end_line metadata.
    _ = (path, source)
    return []


def chunk_markdown_source(path: str, source: str) -> list[CodeChunk]:
    """Split Markdown content into heading-delimited chunks with line range metadata."""
    # TODO: Split Markdown by headings while tracking start_line, end_line, and heading title.
    _ = (path, source)
    return []


def chunk_document(doc: LoadedDocument) -> list[CodeChunk]:
    """Dispatch a LoadedDocument to the appropriate language chunker."""
    # TODO: Route .py files to chunk_python_source and .md files to chunk_markdown_source.
    _ = doc
    return []


def chunk_repository(docs: list[LoadedDocument]) -> list[CodeChunk]:
    """Chunk a collection of LoadedDocument objects from a repository."""
    # TODO: Aggregate chunks across all loaded documents.
    _ = docs
    return []

