"""Central configuration, filesystem paths, and model identifiers for dev-copilot."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
SUPPORTED_EXTENSIONS: tuple[str, ...] = (".py", ".md")


@dataclass(frozen=True, slots=True)
class Settings:
    """Application settings loaded from environment variables with sensible defaults."""

    repos_dir: Path = Path(os.getenv("COPILOT_REPOS_DIR", str(PROJECT_ROOT / "data" / "repos")))
    chroma_dir: Path = Path(os.getenv("COPILOT_CHROMA_DIR", str(PROJECT_ROOT / "chroma_db")))
    eval_questions_path: Path = Path(
        os.getenv("COPILOT_EVAL_QUESTIONS_PATH", str(PROJECT_ROOT / "data" / "eval" / "questions.json"))
    )
    eval_results_path: Path = Path(
        os.getenv("COPILOT_EVAL_RESULTS_PATH", str(PROJECT_ROOT / "evals" / "results.md"))
    )

    embedding_model: str = os.getenv(
        "COPILOT_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
    )
    reranker_model: str = os.getenv(
        "COPILOT_RERANKER_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2"
    )

    default_top_k: int = int(os.getenv("COPILOT_DEFAULT_TOP_K", "5"))
    rrf_k: int = int(os.getenv("COPILOT_RRF_K", "60"))

    api_host: str = os.getenv("COPILOT_API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("COPILOT_API_PORT", "8000"))


def get_settings() -> Settings:
    """Return the active Settings instance."""
    return Settings()


settings: Settings = get_settings()

