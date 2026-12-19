import unittest

from exercise import to_claude_tools, to_tool_result, pick_transport, who_controls

SCHEMA = {"type": "object", "properties": {"service": {"type": "string"}}, "required": ["service"]}
LISTING = [{"name": "get_service_status", "description": "Health of one service.", "inputSchema": SCHEMA},
           {"name": "ping", "inputSchema": {"type": "object"}}]


class Tests(unittest.TestCase):
    def test_tools_map_to_claude_shape(self):
        out = to_claude_tools(LISTING)
        self.assertEqual(out[0], {"name": "get_service_status", "description": "Health of one service.",
                                  "input_schema": SCHEMA})

    def test_missing_description_is_empty_string(self):
        self.assertEqual(to_claude_tools(LISTING)[1]["description"], "")

    def test_tool_result_joins_text_and_keeps_id(self):
        r = to_tool_result("toolu_9", {"content": [{"type": "text", "text": "a"}, {"type": "image", "data": "x"},
                                                  {"type": "text", "text": "b"}]})
        self.assertEqual(r, {"type": "tool_result", "tool_use_id": "toolu_9", "content": "a\nb", "is_error": False})

    def test_is_error_carries_over(self):
        r = to_tool_result("t1", {"content": [{"type": "text", "text": "Unknown service"}], "isError": True})
        self.assertIs(r["is_error"], True)

    def test_stdio_and_streamable_http(self):
        self.assertEqual(pick_transport({"command": "python", "args": ["server.py"]}), "stdio")
        self.assertEqual(pick_transport({"url": "https://mcp.example.com/mcp"}), "streamable-http")

    def test_legacy_sse_rejected(self):
        with self.assertRaises(ValueError):
            pick_transport({"url": "https://old.example.com/sse", "transport": "sse"})
        with self.assertRaises(ValueError):
            pick_transport({})

    def test_who_controls(self):
        self.assertEqual([who_controls(p) for p in ("tools", "resources", "prompts")],
                         ["model", "application", "user"])

    def test_unknown_primitive(self):
        with self.assertRaises(ValueError):
            who_controls("sampling")


if __name__ == "__main__":
    unittest.main(verbosity=1)
