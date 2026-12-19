"""Example 3: print an answer with numbered sources.

Works live, or offline on a saved response so you can study the shape
without a key:

    python examples/03_citations.py --offline     # uses sample_response.json
    python examples/03_citations.py               # live call (needs ANTHROPIC_API_KEY)
"""
from __future__ import annotations

import argparse
import json
import os

import anthropic

from _common import MODEL, require_key
from citations import render_with_citations, search_queries

HERE = os.path.dirname(os.path.abspath(__file__))
QUESTION = ("According to Anthropic's current docs, what does the web search tool cost "
            "per 1,000 searches, and which parameter caps searches per request?")


def print_cited(content) -> None:
    print("Searches:", search_queries(content) or "(none)")
    answer, sources = render_with_citations(content)
    print("\nAnswer:\n" + answer + "\n\nSources:")
    for n, s in enumerate(sources, 1):
        print(f"  [{n}] {s['title']} - {s['url']}")
        print(f"      \"{s['cited_text']}\"")


def main(argv=None, client: anthropic.Anthropic | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--offline", action="store_true")
    args = p.parse_args(argv)
    if args.offline:
        with open(os.path.join(HERE, "sample_response.json"), encoding="utf-8") as f:
            print_cited(json.load(f)["content"])
        return 0
    if client is None:
        require_key()
        client = anthropic.Anthropic()
    response = client.messages.create(
        model=MODEL, max_tokens=1024,
        tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 3,
                "allowed_domains": ["platform.claude.com"]}],
        messages=[{"role": "user", "content": QUESTION}],
    )
    print_cited(response.content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
