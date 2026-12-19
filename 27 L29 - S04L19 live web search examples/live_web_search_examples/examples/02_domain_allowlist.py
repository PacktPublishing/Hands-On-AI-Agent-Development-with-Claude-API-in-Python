"""Example 2: restrict (or exclude) the sites Claude may search.

allowed_domains  -> only these sites
blocked_domains  -> any site except these
Never both in one request: the API returns a 400. Domains are bare
("example.com" or "example.com/blog"), no https://.

    python examples/02_domain_allowlist.py              # docs only
    python examples/02_domain_allowlist.py --blocked    # open web minus reddit.com
"""
from __future__ import annotations

import argparse

import anthropic

from _common import MODEL, require_key

QUESTION = "Which parameter caps how many web searches Claude runs per request?"


def web_search_tool(*, allowed=None, blocked=None, max_uses=3) -> dict:
    if allowed and blocked:
        raise ValueError("Use allowed_domains or blocked_domains, not both (the API returns 400).")
    for d in list(allowed or []) + list(blocked or []):
        if "://" in d:
            raise ValueError(f"Domains are bare, without a scheme: {d!r}")
    tool = {"type": "web_search_20250305", "name": "web_search", "max_uses": max_uses}
    if allowed:
        tool["allowed_domains"] = list(allowed)
    if blocked:
        tool["blocked_domains"] = list(blocked)
    return tool


def main(argv=None, client: anthropic.Anthropic | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--blocked", action="store_true")
    p.add_argument("--question", default=QUESTION)
    args = p.parse_args(argv)
    tool = (web_search_tool(blocked=["reddit.com"]) if args.blocked
            else web_search_tool(allowed=["platform.claude.com"]))
    print("Tool:", tool)
    if client is None:
        require_key()
        client = anthropic.Anthropic()
    response = client.messages.create(
        model=MODEL, max_tokens=1024, tools=[tool],
        messages=[{"role": "user", "content": args.question}],
    )
    urls = [r.url for b in response.content if b.type == "web_search_tool_result"
            and isinstance(b.content, list) for r in b.content]
    print("Result URLs:")
    for u in urls:
        print("  ", u)
    print("\n" + "".join(b.text for b in response.content if b.type == "text").strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
