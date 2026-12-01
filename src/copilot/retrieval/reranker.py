"""Cross-encoder reranker for refining candidate code chunks."""

from __future__ import annotations

from copilot.config import settings
from copilot.ingest.chunker import CodeChunk


class CrossEncoderReranker:
    """Reranks candidate chunks against a natural-language question using a cross-encoder."""

    def __init__(self, model_name: str = settings.reranker_model) -> None:
        """Configure cross-encoder model identifier without eagerly loading weights."""
        self.model_name = model_name
        # TODO: Lazily load `sentence_transformers.CrossEncoder(self.model_name)`.

    def rerank(
        self,
        question: str,
        candidates: list[tuple[CodeChunk, float]],
        top_k: int = settings.default_top_k,
    ) -> list[tuple[CodeChunk, float]]:
        """Score `(question, chunk.content)` pairs and return the top-k reranked chunks."""
        # TODO: Run CrossEncoder.predict on candidate pairs and sort by cross-encoder score.
        _ = (question, top_k)
        return candidates[:top_k]

