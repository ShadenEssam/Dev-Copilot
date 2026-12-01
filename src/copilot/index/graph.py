"""AST and NetworkX code dependency graph tracking imports, classes, and function calls."""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any


class CodeGraphIndex:
    """Directed symbol graph (imports, class definitions, and call edges) built with ast and networkx."""

    def __init__(self) -> None:
        """Initialize an empty code graph container."""
        self._graph: Any = None
        # TODO: Initialize `networkx.DiGraph()` to store symbol nodes and import/call edges.

    def build_from_repo(self, repo_path: Path) -> None:
        """Parse Python files in `repo_path` with `ast` and populate the NetworkX graph."""
        # TODO: Walk .py files, parse ASTs, and add edges for imports, inheritance, and calls.
        _ = (ast, repo_path)

    def get_callers(self, symbol_name: str) -> list[str]:
        """Return symbols that call or reference `symbol_name`."""
        # TODO: Query incoming call edges in the NetworkX DiGraph.
        _ = symbol_name
        return []

    def get_callees(self, symbol_name: str) -> list[str]:
        """Return symbols called or imported by `symbol_name`."""
        # TODO: Query outgoing call/import edges in the NetworkX DiGraph.
        _ = symbol_name
        return []

