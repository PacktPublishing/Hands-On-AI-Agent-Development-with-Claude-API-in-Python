"""Example 1: the smallest possible web search call.

One tool entry. Anthropic runs the searches; you write no search code.

    python examples/01_basic_search.py
    python examples/01_basic_search.py "What did Anthropic announce this week?"
"""
from __future__ import annotations

import sys

import anthropic

from _common import MODEL, require_key

QUESTION = "What is the latest stable version of Python, and when was it released?"


def build_request(question: str) -> dict:
    return {
        "model": MODEL,
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": question}],
        "tools": [{"type": "web_search_20250305", "name": "web_search", "max_uses": 3}],
    }


def main(argv=None, client: anthropic.Anthropic | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    question = " ".join(argv) or QUESTION
    if client is None:
        require_key()
        client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
    response = client.messages.create(**build_request(question))

    # The content is a list of blocks: text, server_tool_use, web_search_tool_result, text...
    for block in response.content:
        if block.type == "server_tool_use":
            print(f"[searched] {block.input.get('query')}")
        elif block.type == "text":
            print(block.text, end="")
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
