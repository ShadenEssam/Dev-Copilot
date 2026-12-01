"""Evaluation runner comparing retrieval variants on hit@1, hit@5, and latency."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from copilot.config import settings
from copilot.retrieval.hybrid import HybridRetriever

VariantName = Literal["basic_vector", "hybrid_rerank", "hybrid_rerank_graph"]

VARIANTS: tuple[VariantName, ...] = (
    "basic_vector",
    "hybrid_rerank",
    "hybrid_rerank_graph",
)


@dataclass(frozen=True, slots=True)
class EvalQuestion:
    """Single benchmark question paired with its ground-truth expected file."""

    question: str
    expected_file: str
    repo: str = "dev-copilot"
    question_id: str | None = None


@dataclass(frozen=True, slots=True)
class VariantMetrics:
    """Aggregated evaluation metrics for a single retrieval configuration."""

    variant: VariantName
    hit_at_1: float
    hit_at_5: float
    avg_latency_ms: float


def load_eval_questions(path: Path = settings.eval_questions_path) -> list[EvalQuestion]:
    """Load evaluation benchmark entries from `data/eval/questions.json`."""
    raw_items = json.loads(path.read_text(encoding="utf-8"))
    return [
        EvalQuestion(
            question_id=item.get("id"),
            repo=item.get("repo", "dev-copilot"),
            question=item["question"],
            expected_file=item["expected_file"],
        )
        for item in raw_items
    ]


def evaluate_variant(
    retriever: HybridRetriever,
    questions: list[EvalQuestion],
    variant: VariantName,
) -> VariantMetrics:
    """Run all benchmark questions against one retrieval variant and compute metrics."""
    # TODO: Configure `retriever.retrieve(...)` flags per variant:
    #   - basic_vector:        use_hybrid=False, use_reranker=False, expand_graph=False
    #   - hybrid_rerank:       use_hybrid=True,  use_reranker=True,  expand_graph=False
    #   - hybrid_rerank_graph: use_hybrid=True,  use_reranker=True,  expand_graph=True
    # Measure per-query latency and compute hit@1 and hit@5 against `expected_file`.
    _ = (retriever, questions)
    return VariantMetrics(variant=variant, hit_at_1=0.0, hit_at_5=0.0, avg_latency_ms=0.0)


def write_results_markdown(
    metrics: list[VariantMetrics],
    output_path: Path = settings.eval_results_path,
) -> None:
    """Write formatted evaluation comparison table to `evals/results.md`."""
    # TODO: Include timestamp, dataset size, and per-question failure breakdown.
    lines = [
        "# Retrieval Evaluation Results",
        "",
        "| Variant | Hit@1 | Hit@5 | Avg Latency (ms) |",
        "| :--- | ---: | ---: | ---: |",
    ]
    for row in metrics:
        lines.append(
            f"| `{row.variant}` | {row.hit_at_1:.2f} | {row.hit_at_5:.2f} | {row.avg_latency_ms:.1f} |"
        )
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    """Entry point for running all retrieval evaluation variants."""
    questions = load_eval_questions()
    retriever = HybridRetriever()
    results = [evaluate_variant(retriever, questions, variant) for variant in VARIANTS]
    write_results_markdown(results)


if __name__ == "__main__":
    main()
