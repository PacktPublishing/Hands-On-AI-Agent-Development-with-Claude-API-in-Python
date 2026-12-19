"""Shared helpers for the numbered examples. Run examples from the project root."""
from __future__ import annotations

import os
import sys

# Let `python examples/0N_*.py` import citations.py from the project root.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")


def require_key() -> None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit(
            "Set ANTHROPIC_API_KEY in your shell first (never paste it into a file):\n"
            "  export ANTHROPIC_API_KEY=...   # macOS/Linux\n"
            "  setx ANTHROPIC_API_KEY ...     # Windows, then open a new terminal"
        )
