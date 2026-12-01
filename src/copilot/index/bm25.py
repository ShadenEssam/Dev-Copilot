"""BM25 lexical keyword index over repository code and documentation chunks."""

from __future__ import annotations

from copilot.config import settings
from copilot.ingest.chunker import CodeChunk


class BM25KeywordIndex:
    """In-memory BM25 keyword index built with rank-bm25."""

    def __init__(self) -> None:
        """Initialize empty BM25 index state."""
        self._chunks_by_repo: dict[str, list[CodeChunk]] = {}
        # TODO: Store rank_bm25.BM25Okapi instances per repository.

    def build(self, repo: str, chunks: list[CodeChunk]) -> None:
        """Tokenize code chunks and construct the BM25 index for a repository."""
        # TODO: Split identifiers/snake_case/camelCase tokens and instantiate BM25Okapi.
        self._chunks_by_repo[repo] = list(chunks)

    def search(self, repo: str, query: str, top_k: int = settings.default_top_k) -> list[tuple[CodeChunk, float]]:
        """Score a query with BM25 and return the top-k matching chunks."""
        # TODO: Tokenize query, compute BM25 scores, and return sorted (CodeChunk, score) pairs.
        _ = (repo, query, top_k)
        return []

