"""ChromaDB vector store index backed by sentence-transformers embeddings."""

from __future__ import annotations

from pathlib import Path

from copilot.config import settings
from copilot.ingest.chunker import CodeChunk


class VectorStoreIndex:
    """Persistent semantic vector index over repository code chunks."""

    def __init__(
        self,
        persist_dir: Path = settings.chroma_dir,
        embedding_model: str = settings.embedding_model,
    ) -> None:
        """Initialize vector store configuration without loading heavy models yet."""
        self.persist_dir = persist_dir
        self.embedding_model = embedding_model
        # TODO: Lazily initialize SentenceTransformer encoder and chromadb.PersistentClient.

    def index_chunks(self, repo: str, chunks: list[CodeChunk]) -> None:
        """Compute embeddings for chunks and upsert them into the repo's Chroma collection."""
        # TODO: Encode chunk contents with sentence-transformers and upsert metadata + vectors.
        _ = (repo, chunks)

    def search(self, repo: str, query: str, top_k: int = settings.default_top_k) -> list[tuple[CodeChunk, float]]:
        """Return top-k semantically similar chunks with similarity scores."""
        # TODO: Embed query and query Chroma collection for `repo`.
        _ = (repo, query, top_k)
        return []

