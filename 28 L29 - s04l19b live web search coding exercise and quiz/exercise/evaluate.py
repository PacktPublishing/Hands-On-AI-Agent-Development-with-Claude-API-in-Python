import unittest

from exercise import build_web_search_tool, render_with_citations, search_report

PRICING = "https://platform.claude.com/docs/en/about-claude/pricing"
TOOL = "https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool"


def cite(url, title, text="quoted"):
    return {"type": "web_search_result_location", "url": url, "title": title,
            "encrypted_index": "x", "cited_text": text}


CONTENT = [
    {"type": "text", "text": "Let me search."},
    {"type": "server_tool_use", "id": "s1", "name": "web_search",
     "input": {"query": "web search tool pricing"}},
    {"type": "web_search_tool_result", "tool_use_id": "s1", "content": [
        {"type": "web_search_result", "url": PRICING, "title": "Pricing",
         "encrypted_content": "abc", "page_age": None}]},
    {"type": "text", "text": " It costs $10 per 1,000 searches.",
     "citations": [cite(PRICING, "Pricing", "$10 USD per 1,000 searches")]},
    {"type": "text", "text": " Use max_uses.",
     "citations": [cite(TOOL, "Web search tool"), cite(PRICING, "Pricing", "later quote")]},
]


class TestBuildTool(unittest.TestCase):
    def test_default_tool(self):
        self.assertEqual(build_web_search_tool(),
                         {"type": "web_search_20250305", "name": "web_search", "max_uses": 3})

    def test_allowlist(self):
        tool = build_web_search_tool(max_uses=2, allowed_domains=["platform.claude.com"])
        self.assertEqual(tool["max_uses"], 2)
        self.assertEqual(tool["allowed_domains"], ["platform.claude.com"])
        self.assertNotIn("blocked_domains", tool)

    def test_blocklist(self):
        tool = build_web_search_tool(blocked_domains=("reddit.com",))
        self.assertEqual(tool["blocked_domains"], ["reddit.com"])
        self.assertNotIn("allowed_domains", tool)

    def test_both_lists_rejected(self):
        with self.assertRaises(ValueError):
            build_web_search_tool(allowed_domains=["a.com"], blocked_domains=["b.com"])

    def test_scheme_rejected(self):
        with self.assertRaises(ValueError):
            build_web_search_tool(allowed_domains=["https://a.com"])

    def test_bad_max_uses(self):
        for bad in (0, -1, "3", 2.5):
            with self.assertRaises(ValueError):
                build_web_search_tool(max_uses=bad)

    def test_empty_lists_omitted(self):
        tool = build_web_search_tool(allowed_domains=[], blocked_domains=None)
        self.assertEqual(set(tool), {"type", "name", "max_uses"})


class TestCitations(unittest.TestCase):
    def test_markers_after_each_block(self):
        text, _ = render_with_citations(CONTENT)
        self.assertEqual(text, "Let me search. It costs $10 per 1,000 searches.[1] Use max_uses.[2][1]")

    def test_sources_deduplicated_first_quote_kept(self):
        _, sources = render_with_citations(CONTENT)
        self.assertEqual([s["url"] for s in sources], [PRICING, TOOL])
        self.assertEqual(sources[0], {"url": PRICING, "title": "Pricing",
                                      "cited_text": "$10 USD per 1,000 searches"})

    def test_missing_none_and_other_citations(self):
        blocks = [{"type": "text", "text": "a", "citations": None},
                  {"type": "text", "text": "b"},
                  {"type": "text", "text": "c", "citations": [{"type": "char_location", "url": "u"}]}]
        self.assertEqual(render_with_citations(blocks), ("abc", []))

    def test_same_url_twice_in_block_marked_once(self):
        block = {"type": "text", "text": "x", "citations": [cite(PRICING, "P"), cite(PRICING, "P")]}
        self.assertEqual(render_with_citations([block])[0], "x[1]")


class TestSearchReport(unittest.TestCase):
    def test_report(self):
        err = {"type": "web_search_tool_result", "tool_use_id": "s2",
               "content": {"type": "web_search_tool_result_error", "error_code": "max_uses_exceeded"}}
        resp = {"content": CONTENT + [err],
                "usage": {"input_tokens": 9, "output_tokens": 3,
                          "server_tool_use": {"web_search_requests": 1}}}
        self.assertEqual(search_report(resp), {"queries": ["web search tool pricing"],
                                               "errors": ["max_uses_exceeded"],
                                               "web_search_requests": 1})

    def test_report_without_server_usage(self):
        resp = {"content": [{"type": "text", "text": "hi"}], "usage": {"input_tokens": 1}}
        self.assertEqual(search_report(resp), {"queries": [], "errors": [], "web_search_requests": 0})


if __name__ == "__main__":
    unittest.main()
