"""FastAPI service exposing POST /ask for repository Q&A retrieval."""

from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="dev-copilot API",
    version="0.1.0",
    description="Repository indexing and hybrid code retrieval API.",
)


class AskRequest(BaseModel):
    """Request payload for querying an indexed repository."""

    repo: str = Field(..., description="Identifier or folder name of the indexed repository.")
    question: str = Field(..., description="Natural-language question about the codebase.")


class SnippetResult(BaseModel):
    """A top-ranked file snippet returned for a repository question."""

    path: str
    symbol_name: str | None = None
    start_line: int
    end_line: int
    score: float
    snippet: str


class AskResponse(BaseModel):
    """Response payload containing top matching files and code snippets."""

    repo: str
    question: str
    results: list[SnippetResult] = Field(default_factory=list)


@app.get("/health")
def health() -> dict[str, str]:
    """Return service health status."""
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    """Retrieve top relevant files and code snippets for a repository question."""
    # TODO: Invoke HybridRetriever.retrieve(repo=request.repo, question=request.question)
    #       and map RetrievedChunk objects into SnippetResult items.
    return AskResponse(repo=request.repo, question=request.question, results=[])

