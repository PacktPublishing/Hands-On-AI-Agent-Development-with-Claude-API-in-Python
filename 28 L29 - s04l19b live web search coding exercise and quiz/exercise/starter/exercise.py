"""Coding exercise: Live web search with Claude.

Standard library only. No API key. No network.
Everything here works on plain dicts shaped like the Claude Messages API,
so you can build and test it offline.
"""

TOOL_TYPE = "web_search_20250305"


def build_web_search_tool(max_uses=3, allowed_domains=None, blocked_domains=None):
    """Return the web search tool definition for the Messages API `tools` list.

    - Always include "type" (TOOL_TYPE), "name" ("web_search") and "max_uses".
    - max_uses must be a positive int, otherwise raise ValueError.
    - Add "allowed_domains" or "blocked_domains" (as lists) only when given
      and non-empty.
    - Passing both lists is a 400 error at the API: raise ValueError instead.
    - Domains are bare ("example.com", "example.com/blog"). If any domain
      contains "://", raise ValueError.
    """
    # TODO
    raise NotImplementedError


def render_with_citations(content):
    """Return (answer_text, sources).

    - Only "text" blocks contribute to answer_text, joined with no separator,
      then stripped.
    - A text block's "citations" may be missing or None. Only citations with
      type "web_search_result_location" count.
    - Give each distinct URL a number in first-cited order, starting at 1.
    - After each text block, append one marker per distinct source cited in
      that block, in the order cited, like "[1][2]".
    - sources: list of {"url", "title", "cited_text"} dicts (from the first
      citation of each URL), in number order.
    """
    # TODO
    raise NotImplementedError


def search_report(response):
    """Return {"queries": [...], "errors": [...], "web_search_requests": n}.

    - queries: input["query"] of every "server_tool_use" block named
      "web_search", in order.
    - errors: error_code of every "web_search_tool_result" block whose
      "content" is a dict of type "web_search_tool_result_error" (a failed
      search still comes back with HTTP 200).
    - web_search_requests: response["usage"]["server_tool_use"]
      ["web_search_requests"], or 0 if any part is missing.
    """
    # TODO
    raise NotImplementedError
