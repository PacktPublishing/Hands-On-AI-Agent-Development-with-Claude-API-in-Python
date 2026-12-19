"""Coding exercise: Live web search with Claude (solution).

Standard library only. No API key. No network.
"""

TOOL_TYPE = "web_search_20250305"


def build_web_search_tool(max_uses=3, allowed_domains=None, blocked_domains=None):
    """Return the web search tool definition for the Messages API `tools` list."""
    if not isinstance(max_uses, int) or isinstance(max_uses, bool) or max_uses < 1:
        raise ValueError("max_uses must be a positive integer")
    if allowed_domains and blocked_domains:
        raise ValueError("Use allowed_domains or blocked_domains, not both")
    for domain in list(allowed_domains or []) + list(blocked_domains or []):
        if "://" in domain:
            raise ValueError("Domains are bare, without http:// or https://: " + domain)
    tool = {"type": TOOL_TYPE, "name": "web_search", "max_uses": max_uses}
    if allowed_domains:
        tool["allowed_domains"] = list(allowed_domains)
    if blocked_domains:
        tool["blocked_domains"] = list(blocked_domains)
    return tool


def render_with_citations(content):
    """Return (answer_text, sources) with [n] markers after each cited text block."""
    sources = []
    number_by_url = {}
    parts = []
    for block in content:
        if block.get("type") != "text":
            continue
        marks = []
        for cite in block.get("citations") or []:
            if cite.get("type") != "web_search_result_location":
                continue
            url = cite["url"]
            if url not in number_by_url:
                sources.append({"url": url, "title": cite.get("title"),
                                "cited_text": cite.get("cited_text")})
                number_by_url[url] = len(sources)
            n = number_by_url[url]
            if n not in marks:
                marks.append(n)
        parts.append(block.get("text", "") + "".join("[%d]" % n for n in marks))
    return "".join(parts).strip(), sources


def search_report(response):
    """Summarize the searches in a response dict: queries, error codes, billed count."""
    content = response.get("content") or []
    queries = [
        (b.get("input") or {}).get("query", "")
        for b in content
        if b.get("type") == "server_tool_use" and b.get("name") == "web_search"
    ]
    errors = []
    for b in content:
        if b.get("type") != "web_search_tool_result":
            continue
        inner = b.get("content")
        if isinstance(inner, dict) and inner.get("type") == "web_search_tool_result_error":
            errors.append(inner.get("error_code"))
    server = (response.get("usage") or {}).get("server_tool_use") or {}
    return {
        "queries": queries,
        "errors": errors,
        "web_search_requests": server.get("web_search_requests", 0),
    }
