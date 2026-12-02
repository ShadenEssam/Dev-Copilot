"""Code and documentation chunker splitting files per function/class with line metadata."""
import ast
import ast
from collections.abc import Iterator
from dataclasses import dataclass, replace
from pathlib import Path

from copilot.ingest.loader import LoadedDocument, load_repository_files

DEFAULT_WINDOW_LINES: int = 40


@dataclass(frozen=True, slots=True)
class CodeChunk:
    """A semantic unit of source code or documentation with location metadata."""

    chunk_id: str
    path: str
    symbol_name: str | None
    start_line: int
    end_line: int
    content: str
    kind: str = "module"
    repo: str = ""

    @property
    def text(self) -> str:
        """Alias for `content` to support callers expecting `.text`."""
        return self.content


def _node_span(node: ast.AST) -> tuple[int, int]:
    """Return 1-based inclusive (start_line, end_line) including any decorators."""
    decorators = getattr(node, "decorator_list", ())
    start_line = min((d.lineno for d in decorators), default=getattr(node, "lineno", 1))
    end_line = getattr(node, "end_lineno", None) or getattr(node, "lineno", start_line)
    return start_line, max(start_line, end_line)


def _make_chunk(
    path: str,
    lines: list[str],
    symbol_name: str | None,
    kind: str,
    start_line: int,
    end_line: int,
) -> CodeChunk | None:
    """Slice 1-based inclusive line range into a CodeChunk, skipping empty text."""
    text = "\n".join(lines[start_line - 1 : end_line])
    if not text.strip():
        return None
    label = symbol_name or kind
    return CodeChunk(
        chunk_id=f"{path}::{label}:{start_line}-{end_line}",
        path=path,
        symbol_name=symbol_name,
        kind=kind,
        start_line=start_line,
        end_line=end_line,
        content=text,
    )


def _chunk_fixed_windows(
    path: str,
    source: str,
    window_size: int = DEFAULT_WINDOW_LINES,
    kind: str = "window",
) -> list[CodeChunk]:
    """Split text into non-empty fixed-size line windows."""
    if not source.strip():
        return []
    lines = source.splitlines()
    chunks: list[CodeChunk] = []
    for idx in range(0, len(lines), window_size):
        start_line = idx + 1
        end_line = min(idx + window_size, len(lines))
        chunk = _make_chunk(path, lines, symbol_name=None, kind=kind, start_line=start_line, end_line=end_line)
        if chunk is not None:
            chunks.append(chunk)
    return chunks


def chunk_python_source(path: str, source: str) -> list[CodeChunk]:
    """Split Python source into per-function, per-class, and per-method chunks via ast."""
    if not source.strip():
        return []

    try:
        tree = ast.parse(source)
    except SyntaxError:
        return _chunk_fixed_windows(path, source, window_size=DEFAULT_WINDOW_LINES, kind="window")

    lines = source.splitlines()
    chunks: list[CodeChunk] = []

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start_line, end_line = _node_span(node)
            chunk = _make_chunk(path, lines, node.name, "function", start_line, end_line)
            if chunk is not None:
                chunks.append(chunk)
        elif isinstance(node, ast.ClassDef):
            start_line, end_line = _node_span(node)
            class_chunk = _make_chunk(path, lines, node.name, "class", start_line, end_line)
            if class_chunk is not None:
                chunks.append(class_chunk)

            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    m_start, m_end = _node_span(item)
                    method_chunk = _make_chunk(
                        path, lines, f"{node.name}.{item.name}", "method", m_start, m_end
                    )
                    if method_chunk is not None:
                        chunks.append(method_chunk)

    # Docstring-only / tiny module fallback when no functions or classes exist.
    if not chunks and lines:
        fallback_kind = "docstring" if ast.get_docstring(tree) is not None and len(tree.body) == 1 else "module"
        fallback = _make_chunk(path, lines, symbol_name=None, kind=fallback_kind, start_line=1, end_line=len(lines))
        if fallback is not None:
            chunks.append(fallback)

    return chunks


def chunk_markdown_source(path: str, source: str) -> list[CodeChunk]:
    """Split Markdown content into fixed windows of ~40 lines."""
    return _chunk_fixed_windows(path, source, window_size=DEFAULT_WINDOW_LINES, kind="markdown")


def chunk_document(doc: LoadedDocument) -> list[CodeChunk]:
    """Dispatch a LoadedDocument to the appropriate language chunker."""
    ext = doc.extension.lower()
    if ext == ".py":
        return chunk_python_source(doc.path, doc.content)
    if ext == ".md":
        return chunk_markdown_source(doc.path, doc.content)
    return _chunk_fixed_windows(doc.path, doc.content, window_size=DEFAULT_WINDOW_LINES, kind="window")


def chunk_repository(docs: list[LoadedDocument]) -> list[CodeChunk]:
    """Chunk a collection of LoadedDocument objects from a repository."""
    return [chunk for doc in docs for chunk in chunk_document(doc)]


def _iter_repo_chunks(repos_dir: Path) -> Iterator[tuple[str, int, list[CodeChunk]]]:
    """Yield `(repo_name, file_count, chunks)` for each repository folder in `repos_dir`."""
    if not repos_dir.is_dir():
        return
    for repo_path in sorted(p for p in repos_dir.iterdir() if p.is_dir()):
        docs = load_repository_files(repo_path)
        repo_chunks = [replace(chunk, repo=repo_path.name) for chunk in chunk_repository(docs)]
        yield repo_path.name, len(docs), repo_chunks


def load_and_chunk_all(repos_dir: Path = Path("data/repos")) -> list[CodeChunk]:
    """Load and chunk every repository folder under `repos_dir`, tagging each chunk with `repo`."""
    all_chunks: list[CodeChunk] = []
    for _, _, repo_chunks in _iter_repo_chunks(repos_dir):
        all_chunks.extend(repo_chunks)
    return all_chunks


def _print_ingest_summary(repos_dir: Path = Path("data/repos")) -> None:
    """Print per-repository file and chunk counts plus overall totals."""
    total_files = 0
    total_chunks = 0
    for repo_name, file_count, repo_chunks in _iter_repo_chunks(repos_dir):
        chunk_count = len(repo_chunks)
        total_files += file_count
        total_chunks += chunk_count
        print(f"{repo_name}: {file_count} files, {chunk_count} chunks")
    print(f"Total: {total_files} files, {total_chunks} chunks")


if __name__ == "__main__":
    _print_ingest_summary()
