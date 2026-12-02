"""Repository ingestion package: file discovery and semantic code/markdown chunking."""

from __future__ import annotations

from copilot.ingest.chunker import (
    CodeChunk,
    chunk_document,
    chunk_markdown_source,
    chunk_python_source,
    chunk_repository,
    load_and_chunk_all,
)
from copilot.ingest.loader import LoadedDocument, iter_repo_files, load_repository_files

__all__ = [
    "CodeChunk",
    "LoadedDocument",
    "chunk_document",
    "chunk_markdown_source",
    "chunk_python_source",
    "chunk_repository",
    "iter_repo_files",
    "load_and_chunk_all",
    "load_repository_files",
]

