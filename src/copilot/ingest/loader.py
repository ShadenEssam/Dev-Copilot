"""Repository walker and source file loader for .py and .md files."""

import os
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from copilot.config import SUPPORTED_EXTENSIONS

IGNORED_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        ".venv",
        "venv",
        "env",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        "node_modules",
        "dist",
        "build",
        "chroma_db",
    }
)


@dataclass(frozen=True, slots=True)
class LoadedDocument:

    path: str
    content: str
    extension: str


def iter_repo_files(
    repo_path: Path,
    extensions: tuple[str, ...] = SUPPORTED_EXTENSIONS,
    ignored_dirs: frozenset[str] = IGNORED_DIRS,
) -> Iterator[Path]:
    """Yield repository files matching supported extensions (.py, .md)."""
    root = repo_path.resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"Repository path does not exist or is not a directory: {repo_path}")

    normalized_exts = {ext.lower() for ext in extensions}

    for dirpath, dirnames, filenames in os.walk(root):
        # Prune ignored/hidden directories in-place so os.walk skips descending into them.
        dirnames[:] = sorted(
            d for d in dirnames if d not in ignored_dirs and not d.endswith(".egg-info")
        )
        for filename in sorted(filenames):
            file_path = Path(dirpath) / filename
            if file_path.suffix.lower() in normalized_exts:
                yield file_path


def load_repository_files(
    repo_path: Path,
    extensions: tuple[str, ...] = SUPPORTED_EXTENSIONS,
) -> list[LoadedDocument]:
    """Read all supported files in a repository into LoadedDocument instances."""
    root = repo_path.resolve()
    documents: list[LoadedDocument] = []

    for file_path in iter_repo_files(root, extensions=extensions):
        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        rel_path = file_path.relative_to(root).as_posix()
        documents.append(
            LoadedDocument(
                path=rel_path,
                content=content,
                extension=file_path.suffix.lower(),
            )
        )

    return documents