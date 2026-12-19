"""Example 4: cap the searches, count them, and handle what goes sideways.

- max_uses caps searches per turn. Going over is NOT an exception: you get a
  200 with a web_search_tool_result_error block (error_code max_uses_exceeded).
- usage.server_tool_use.web_search_requests tells you how many searches ran
  (that's what you are billed per search for).
- A long turn can stop with stop_reason "pause_turn": send the assistant
  content back unchanged and call again. Bound that loop.

    python examples/04_max_uses_and_errors.py
"""
from __future__ import annotations

import anthropic

from _common import MODEL, require_key
from citations import render_with_citations, search_errors

QUESTION = ("Compare the current context window and pricing of three Claude models. "
            "Search separately for each one.")
MAX_CONTINUATIONS = 3


def ask(client, question: str, max_uses: int = 1):
    tool = {"type": "web_search_20250305", "name": "web_search", "max_uses": max_uses}
    messages = [{"role": "user", "content": question}]
    response = None
    for _ in range(MAX_CONTINUATIONS + 1):
        response = client.messages.create(model=MODEL, max_tokens=2048,
                                          messages=messages, tools=[tool])
        if response.stop_reason != "pause_turn":
            break
        messages = messages + [{"role": "assistant", "content": response.content}]
    return response


def main(argv=None, client: anthropic.Anthropic | None = None) -> int:
    if client is None:
        require_key()
        client = anthropic.Anthropic()
    response = ask(client, QUESTION, max_uses=1)
    stu = response.usage.server_tool_use
    print("stop_reason:", response.stop_reason)
    print("web_search_requests:", stu.web_search_requests if stu else 0)
    print("search errors:", search_errors(response.content) or "none")
    print("\n" + render_with_citations(response.content)[0])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
