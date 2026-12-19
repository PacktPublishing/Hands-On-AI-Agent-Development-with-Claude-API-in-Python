"""Offline checks. Run: pytest -q  (no API key, no network)."""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

import pytest

import citations
import web_search_demo
from mock_api import make_client, message

CONTENT = [
    {"type": "text", "text": "I'll search the docs."},
    {"type": "server_tool_use", "id": "srvtoolu_1", "name": "web_search",
     "input": {"query": "claude web search tool pricing"}},
    {"type": "web_search_tool_result", "tool_use_id": "srvtoolu_1", "content": [
        {"type": "web_search_result", "url": "https://platform.claude.com/docs/en/about-claude/pricing",
         "title": "Pricing", "encrypted_content": "abc", "page_age": "November 2026"}]},
    {"type": "text", "text": "Web search costs $10 per 1,000 searches.", "citations": [
        {"type": "web_search_result_location", "url": "https://platform.claude.com/docs/en/about-claude/pricing",
         "title": "Pricing", "encrypted_index": "e1", "cited_text": "web search costs $10 USD per 1,000 searches"}]},
    {"type": "text", "text": " Set max_uses to cap searches.", "citations": [
        {"type": "web_search_result_location", "url": "https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool",
         "title": "Web search tool", "encrypted_index": "e2", "cited_text": "The max_uses parameter limits the number of searches"},
        {"type": "web_search_result_location", "url": "https://platform.claude.com/docs/en/about-claude/pricing",
         "title": "Pricing", "encrypted_index": "e3", "cited_text": "Each web search counts as one use"}]},
]


def test_render_numbers_and_dedupes_sources():
    text, sources = citations.render_with_citations(CONTENT)
    assert text.endswith("searches.[1] Set max_uses to cap searches.[2][1]")
    assert [s["title"] for s in sources] == ["Pricing", "Web search tool"]


def test_queries_and_errors():
    assert citations.search_queries(CONTENT) == ["claude web search tool pricing"]
    err = [{"type": "web_search_tool_result", "tool_use_id": "x",
            "content": {"type": "web_search_tool_result_error", "error_code": "max_uses_exceeded"}}]
    assert citations.search_errors(err) == ["max_uses_exceeded"]


def test_both_domain_lists_rejected_locally():
    with pytest.raises(ValueError):
        web_search_demo.web_search_tool(allowed=["a.com"], blocked=["b.com"])


def test_request_shape_and_pause_turn_loop(capsys):
    paused = message(CONTENT[:3], stop_reason="pause_turn")
    final = message(CONTENT, usage={"server_tool_use": {"web_search_requests": 1}})
    client, rec = make_client([paused, final])
    assert web_search_demo.main([], client) == 0
    first, second = rec.requests
    tool = first["body"]["tools"][0]
    assert tool == {"type": "web_search_20250305", "name": "web_search", "max_uses": 3,
                    "allowed_domains": ["platform.claude.com"]}
    # pause_turn: the paused assistant turn is sent back unchanged
    assert second["body"]["messages"][-1]["role"] == "assistant"
    assert second["body"]["messages"][-1]["content"][2]["content"][0]["encrypted_content"] == "abc"
    out = capsys.readouterr().out
    assert "[1] Pricing" in out and "web_search_requests=1" in out


def test_blocked_variant(capsys):
    client, rec = make_client([message(CONTENT)])
    web_search_demo.main(["--blocked"], client)
    tool = rec.requests[0]["body"]["tools"][0]
    assert tool["blocked_domains"] == ["reddit.com"] and "allowed_domains" not in tool
