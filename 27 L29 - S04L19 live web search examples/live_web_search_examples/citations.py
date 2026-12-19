"""Turn a web-search response into text with numbered citations.

Works on SDK objects or plain dicts, so it is easy to test offline.
"""
from __future__ import annotations


def _get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def render_with_citations(content) -> tuple[str, list[dict]]:
    """Return (answer_text, sources).

    Each cited text block gets markers like [1] after it. Sources are
    de-duplicated by URL and numbered in first-cited order.
    """
    sources: list[dict] = []
    index_by_url: dict[str, int] = {}
    parts: list[str] = []
    for block in content:
        if _get(block, "type") != "text":
            continue
        text = _get(block, "text", "")
        marks = []
        for cite in _get(block, "citations") or []:
            if _get(cite, "type") != "web_search_result_location":
                continue
            url = _get(cite, "url")
            if url not in index_by_url:
                sources.append({"url": url, "title": _get(cite, "title"),
                                "cited_text": _get(cite, "cited_text")})
                index_by_url[url] = len(sources)
            n = index_by_url[url]
            if n not in marks:
                marks.append(n)
        parts.append(text + "".join(f"[{n}]" for n in marks))
    return "".join(parts).strip(), sources


def search_queries(content) -> list[str]:
    """The queries Claude ran (server_tool_use blocks named web_search)."""
    return [
        (_get(b, "input") or {}).get("query", "")
        for b in content
        if _get(b, "type") == "server_tool_use" and _get(b, "name") == "web_search"
    ]


def search_errors(content) -> list[str]:
    """Error codes from web_search_tool_result blocks. The API still returns 200."""
    errors = []
    for b in content:
        if _get(b, "type") != "web_search_tool_result":
            continue
        inner = _get(b, "content")
        if not isinstance(inner, list) and _get(inner, "type") == "web_search_tool_result_error":
            errors.append(_get(inner, "error_code"))
    return errors
