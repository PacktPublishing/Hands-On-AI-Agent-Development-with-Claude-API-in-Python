"""9 offline checks. No API key, no network: the server runs in memory or as a local stdio subprocess."""
import json
import os
import sys
import unittest

import anyio

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mcp import Client  # noqa: E402

import client as lab_client  # noqa: E402
import ops_server  # noqa: E402


def in_memory(fn):
    async def go():
        async with Client(ops_server.mcp) as c:
            return await fn(c)
    return anyio.run(go)


def text_of(result):
    return "\n".join(c.text for c in result.content if c.type == "text")


class Task2Tools(unittest.TestCase):
    def test_status_thresholds(self):
        self.assertEqual([ops_server.disk_status(p) for p in (95, 90, 89, 80, 79)],
                         ["critical", "critical", "warning", "warning", "ok"])

    def test_both_tools_are_listed(self):
        async def f(c):
            return sorted(t.name for t in (await c.list_tools()).tools)
        self.assertEqual(in_memory(f), ["check_disk", "list_hosts"])

    def test_check_disk_web01(self):
        async def f(c):
            return await c.call_tool("check_disk", {"host": "web01"})
        r = in_memory(f)
        self.assertFalse(r.is_error)
        self.assertEqual(json.loads(text_of(r)), {"host": "web01", "used_pct": 93, "status": "critical"})

    def test_unknown_host_is_error_not_crash(self):
        async def f(c):
            return await c.call_tool("check_disk", {"host": "mail99"})
        r = in_memory(f)
        self.assertTrue(r.is_error)
        self.assertIn("Unknown host", text_of(r))

    def test_list_hosts(self):
        async def f(c):
            return await c.call_tool("list_hosts", {})
        r = in_memory(f)
        self.assertFalse(r.is_error)
        self.assertEqual([x for x in ("db01", "web01", "web02") if x in text_of(r)], ["db01", "web01", "web02"])


class Task3ResourceAndPrompt(unittest.TestCase):
    def test_runbook_resource(self):
        async def f(c):
            templates = [t.uri_template for t in (await c.list_resource_templates()).resource_templates]
            page = await c.read_resource("runbook://disk")
            return templates, page.contents[0].text
        templates, text = in_memory(f)
        self.assertEqual(templates, ["runbook://{topic}"])
        self.assertIn("/var/log", text)

    def test_triage_prompt(self):
        async def f(c):
            names = [p.name for p in (await c.list_prompts()).prompts]
            got = await c.get_prompt("triage", {"host": "web02"})
            return names, got.messages[0].content.text
        names, text = in_memory(f)
        self.assertEqual(names, ["triage"])
        for needle in ("web02", "check_disk", "runbook://disk"):
            self.assertIn(needle, text)


class Task4StdioClient(unittest.TestCase):
    def test_client_lists_tools_over_stdio(self):
        self.assertEqual(sorted(anyio.run(lab_client.list_tool_names)), ["check_disk", "list_hosts"])

    def test_client_checks_disk_over_stdio(self):
        is_error, text = anyio.run(lab_client.check, "web02")
        self.assertFalse(is_error)
        self.assertEqual(json.loads(text)["status"], "warning")
        is_error, text = anyio.run(lab_client.check, "nope")
        self.assertTrue(is_error)


if __name__ == "__main__":
    unittest.main()
