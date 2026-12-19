"""Ask Claude a question that needs the live web, and print a cited answer.

Uses the web_search server tool: Anthropic runs the searches, you do not
write a search function. Billed per search (snapshot 21 Nov 2026: $10 per
1,000 searches) plus tokens. max_uses caps searches per turn.

Needs ANTHROPIC_API_KEY. Your org admin must not have disabled web search
in the Claude Console.

    python web_search_demo.py                 # docs-only allowlist
    python web_search_demo.py --blocked       # open web, one domain blocked
    python web_search_demo.py --question "What changed in the Claude API this month?"
"""
from __future__ import annotations

import argparse
import os

import anthropic

from citations import render_with_citations, search_errors, search_queries

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
DEFAULT_QUESTION = (
    "According to Anthropic's current docs, what does the web search tool "
    "cost per 1,000 searches, and which parameter caps searches per request?"
)
MAX_CONTINUATIONS = 3  # bounded: never loop forever on pause_turn


def web_search_tool(*, allowed=None, blocked=None, max_uses=3) -> dict:
    if allowed and blocked:
        raise ValueError("Use allowed_domains or blocked_domains, not both (the API returns 400).")
    tool = {"type": "web_search_20250305", "name": "web_search", "max_uses": max_uses}
    if allowed:
        tool["allowed_domains"] = list(allowed)
    if blocked:
        tool["blocked_domains"] = list(blocked)
    return tool


def ask(client: anthropic.Anthropic, question: str, tool: dict):
    messages = [{"role": "user", "content": question}]
    response = None
    for _ in range(MAX_CONTINUATIONS + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=2048,
            messages=messages,
            tools=[tool],
        )
        if response.stop_reason != "pause_turn":
            break
        # Long search turns can pause. Send the paused assistant turn back unchanged.
        messages = messages + [{"role": "assistant", "content": response.content}]
    return response


def main(argv=None, client: anthropic.Anthropic | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--question", default=DEFAULT_QUESTION)
    parser.add_argument("--blocked", action="store_true",
                        help="search the open web but block one domain")
    args = parser.parse_args(argv)

    if args.blocked:
        tool = web_search_tool(blocked=["reddit.com"])
    else:
        tool = web_search_tool(allowed=["platform.claude.com"])

    client = client or anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
    response = ask(client, args.question, tool)

    print("Searches:", search_queries(response.content) or "(none)")
    errors = search_errors(response.content)
    if errors:
        print("Search errors:", errors)
    answer, sources = render_with_citations(response.content)
    print("\nAnswer:\n" + answer + "\n")
    print("Sources:")
    for n, src in enumerate(sources, 1):
        print(f"  [{n}] {src['title']} - {src['url']}")
        print(f"      \"{src['cited_text']}\"")
    stu = response.usage.server_tool_use
    print(f"\nstop_reason={response.stop_reason}  input_tokens={response.usage.input_tokens}  "
          f"output_tokens={response.usage.output_tokens}  "
          f"web_search_requests={stu.web_search_requests if stu else 0}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
