"""CLI entry point for `python -m copilot.ingest`."""

from __future__ import annotations

from copilot.ingest.chunker import _print_ingest_summary

if __name__ == "__main__":
    _print_ingest_summary()

