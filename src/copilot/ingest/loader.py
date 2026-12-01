"""Repository walker and source file loader for .py and .md files."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from copilot.config import SUPPORTED_EXTENSIONS


@dataclass(frozen=True, slots=True)
class LoadedDocument:
    """Raw file content loaded from a repository."""

    path: str
    content: str
    extension: str


def iter_repo_files(
    repo_path: Path,
    extensions: tuple[str, ...] = SUPPORTED_EXTENSIONS,
) -> Iterator[Path]:
    """Yield repository files matching supported extensions (.py, .md)."""
    # TODO: Walk repo_path recursively, ignore .git / virtualenvs / caches, and yield matching files.
    _ = (repo_path, extensions)
    yield from ()


def load_repository_files(
    repo_path: Path,
    extensions: tuple[str, ...] = SUPPORTED_EXTENSIONS,
) -> list[LoadedDocument]:
    """Read all supported files in a repository into LoadedDocument instances."""
    # TODO: Iterate with iter_repo_files, read UTF-8 text safely, and store repo-relative paths.
    _ = (repo_path, extensions)
    return []

