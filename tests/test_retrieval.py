"""Smoke and interface tests for indexing, hybrid retrieval, API, and roadmap stubs."""

from __future__ import annotations

import copilot.agents
import copilot.mcp_server
from copilot.api.main import AskRequest, AskResponse, app, ask
from copilot.index import BM25KeywordIndex, CodeGraphIndex, VectorStoreIndex
from copilot.retrieval import (
    CrossEncoderReranker,
    HybridRetriever,
    RetrievedChunk,
    reciprocal_rank_fusion,
)


def test_retrieval_and_index_stubs() -> None:
    """Verify index, reranker, and hybrid retriever stubs import and execute."""
    vector_store = VectorStoreIndex()
    bm25_index = BM25KeywordIndex()
    code_graph = CodeGraphIndex()
    reranker = CrossEncoderReranker()

    assert reciprocal_rank_fusion([]) == []
    assert code_graph.get_callers("func") == []
    assert code_graph.get_callees("func") == []
    assert reranker.rerank("how does it work?", []) == []

    retriever = HybridRetriever(
        vector_store=vector_store,
        bm25_index=bm25_index,
        code_graph=code_graph,
        reranker=reranker,
    )
    results = retriever.retrieve(repo="dev-copilot", question="Where is chunking?")
    assert results == []
    assert RetrievedChunk is not None


def test_api_and_roadmap_packages() -> None:
    """Verify FastAPI /ask stub and Phase 2 empty packages import cleanly."""
    assert app.title == "dev-copilot API"
    response = ask(AskRequest(repo="dev-copilot", question="What does loader do?"))
    assert isinstance(response, AskResponse)
    assert response.repo == "dev-copilot"
    assert response.results == []
    assert copilot.agents is not None
    assert copilot.mcp_server is not None

