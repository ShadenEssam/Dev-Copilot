# dev-copilot

A Python 3.11 repository intelligence and autonomous issue-resolution system. **dev-copilot** indexes source repositories to answer codebase questions accurately (Phase 1) and will orchestrate a multi-agent engineering team to fix GitHub issues (Phase 2+).

## Architecture

### Phase 1: Repository Knowledge
1. **Ingest (`src/copilot/ingest/`)**: Walks a target repository, reads `.py` and `.md` files, and splits code into semantic chunks per function or class with rich metadata (`path`, `symbol_name`, `start_line`, `end_line`).
2. **Index (`src/copilot/index/`)**:
   - **Vector Store (`vector_store.py`)**: Semantic embeddings via `sentence-transformers` persisted in ChromaDB (`chroma_db/`).
   - **Keyword Index (`bm25.py`)**: Lexical search over tokenized code and docs using `rank-bm25`.
   - **Code Graph (`graph.py`)**: Static dependency and call graph (imports, class inheritance, and function/method calls) built with Python's `ast` module and `networkx`.
3. **Retrieval (`src/copilot/retrieval/`)**:
   - **Hybrid Search (`hybrid.py`)**: Combines vector similarity and BM25 scores via Reciprocal Rank Fusion (RRF), with optional 1-hop graph expansion (callers and callees of top chunks).
   - **Reranker (`reranker.py`)**: Cross-encoder reranking of fused candidate chunks.
4. **API (`src/copilot/api/main.py`)**: FastAPI service exposing `POST /ask` (`{repo, question}`) that returns top relevant files and code snippets.
5. **Evals (`evals/run_eval.py`)**: Evaluation harness running benchmark queries from `data/eval/questions.json` across three retrieval variants (`basic_vector`, `hybrid_rerank`, `hybrid_rerank_graph`) and writing `hit@1`, `hit@5`, and latency metrics to `evals/results.md`.

### Later Phases: Autonomous Agents & Tooling (Roadmap)
> **Note:** The packages below are currently empty placeholders reserved for upcoming phases.

- **`src/copilot/agents/`**: LangGraph multi-agent workflow (`planner`, `coder`, `tester`, `reviewer`) for planning changes, editing code, running test suites, and reviewing patches to resolve GitHub issues.
- **`src/copilot/mcp_server/`**: Model Context Protocol (MCP) server exposing structured tools for filesystem access, test execution, `git` operations, and GitHub issues/PRs.
- **Agent-to-Agent (A2A) Links**: Protocol bridges enabling external and specialized agents to collaborate with the `dev-copilot` workflow.

## Project Structure

```text
dev-copilot/
├── README.md
├── requirements.txt
├── pyproject.toml
├── .gitignore
├── .env.example
├── Dockerfile
├── .github/workflows/ci.yml
├── data/
│   ├── repos/                  # Cloned target repos (git-ignored)
│   └── eval/questions.json     # Benchmark retrieval questions
├── src/copilot/
│   ├── __init__.py
│   ├── config.py               # Settings, paths, and model names
│   ├── ingest/                 # Repo file loader & AST/markdown chunker
│   │   ├── loader.py
│   │   └── chunker.py
│   ├── index/                  # Chroma vector store, BM25, AST/NetworkX graph
│   │   ├── vector_store.py
│   │   ├── bm25.py
│   │   └── graph.py
│   ├── retrieval/              # RRF hybrid retrieval & cross-encoder reranker
│   │   ├── hybrid.py
│   │   └── reranker.py
│   ├── api/                    # FastAPI application (POST /ask)
│   │   └── main.py
│   ├── agents/                 # Phase 2+: LangGraph agents (empty stub)
│   │   └── __init__.py
│   └── mcp_server/             # Phase 2+: MCP tool server (empty stub)
│       └── __init__.py
├── evals/
│   ├── run_eval.py
│   └── results.md
├── tests/
│   ├── test_chunker.py
│   └── test_retrieval.py
└── notebooks/
```

## How to Run

### 1. Environment Setup
Requires **Python 3.11+**.

```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
pip install -e .
```

Copy the example environment file if you want to override default paths or models:

```bash
cp .env.example .env
```

### 2. Run the API Server

```bash
uvicorn copilot.api.main:app --reload --host 0.0.0.0 --port 8000
```

Example request:

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"repo": "sample-repo", "question": "Where are code chunks generated?"}'
```

### 3. Run Evaluations

```bash
python evals/run_eval.py
```

Results (`hit@1`, `hit@5`, and latency across the 3 retrieval variants) are written to `evals/results.md`.

### 4. Run Tests

```bash
pytest
```

