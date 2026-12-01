"""Hybrid search combining vector search, BM25, Reciprocal Rank Fusion, and graph expansion."""

from __future__ import annotations

from dataclasses import dataclass

from copilot.config import settings
from copilot.index.bm25 import BM25KeywordIndex
from copilot.index.graph import CodeGraphIndex
from copilot.index.vector_store import VectorStoreIndex
from copilot.ingest.chunker import CodeChunk
from copilot.retrieval.reranker import CrossEncoderReranker


@dataclass(frozen=True, slots=True)
class RetrievedChunk:
    """A retrieved code chunk annotated with its final score and retrieval source."""

    chunk: CodeChunk
    score: float
    source: str = "hybrid"


def reciprocal_rank_fusion(
    ranked_lists: list[list[tuple[CodeChunk, float]]],
    rrf_k: int = settings.rrf_k,
) -> list[tuple[CodeChunk, float]]:
    """Fuse multiple ranked chunk lists using Reciprocal Rank Fusion (RRF)."""
    # TODO: Compute sum(1.0 / (rrf_k + rank)) per unique chunk_id and sort descending.
    _ = (ranked_lists, rrf_k)
    return []


class HybridRetriever:
    """Orchestrates vector + BM25 RRF fusion, reranking, and optional call-graph expansion."""

    def __init__(
        self,
        vector_store: VectorStoreIndex | None = None,
        bm25_index: BM25KeywordIndex | None = None,
        code_graph: CodeGraphIndex | None = None,
        reranker: CrossEncoderReranker | None = None,
    ) -> None:
        """Initialize the hybrid retriever with index and reranker components."""
        self.vector_store = vector_store or VectorStoreIndex()
        self.bm25_index = bm25_index or BM25KeywordIndex()
        self.code_graph = code_graph or CodeGraphIndex()
        self.reranker = reranker or CrossEncoderReranker()

    def retrieve(
        self,
        repo: str,
        question: str,
        top_k: int = settings.default_top_k,
        use_hybrid: bool = True,
        use_reranker: bool = True,
        expand_graph: bool = False,
    ) -> list[RetrievedChunk]:
        """Retrieve relevant chunks for `question` using the configured retrieval pipeline."""
        # TODO:
        # 1. Run vector search (and BM25 + reciprocal_rank_fusion when `use_hybrid=True`).
        # 2. Rerank candidate chunks when `use_reranker=True`.
        # 3. Optionally append callers/callees from `self.code_graph` when `expand_graph=True`.
        _ = (repo, question, top_k, use_hybrid, use_reranker, expand_graph)
        return []

