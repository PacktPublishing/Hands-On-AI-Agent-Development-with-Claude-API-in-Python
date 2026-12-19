import os
import sys

import anyio

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mcp import Client  # noqa: E402

import mcp_to_claude as bridge  # noqa: E402
import ops_server  # noqa: E402


def quiet(*a, **k):
    pass


def run(coro_fn, *args):
    return anyio.run(coro_fn, *args)


def test_server_offers_tool_resource_prompt():
    async def go():
        async with Client(ops_server.mcp) as c:          # in-memory: no subprocess, no port
            tools = [t.name for t in (await c.list_tools()).tools]
            templates = [r.uri_template for r in (await c.list_resource_templates()).resource_templates]
            prompts = [p.name for p in (await c.list_prompts()).prompts]
            return tools, templates, prompts
    assert run(go) == (["get_service_status"], ["runbook://{service}"], ["incident_summary"])


def test_tool_call_and_unknown_service_is_error():
    async def go():
        async with Client(ops_server.mcp) as c:
            ok = await c.call_tool("get_service_status", {"service": "payments"})
            bad = await c.call_tool("get_service_status", {"service": "nope"})
            return ok, bad
    ok, bad = run(go)
    assert not ok.is_error and "degraded" in ok.content[0].text
    assert bad.is_error and "Unknown service" in bad.content[0].text


def test_mcp_tool_maps_onto_claude_tool_definition():
    async def go():
        async with Client(ops_server.mcp) as c:
            return bridge.to_claude_tool((await c.list_tools()).tools[0])
    t = run(go)
    assert set(t) == {"name", "description", "input_schema"}
    assert t["input_schema"]["required"] == ["service"]


def test_stdio_end_to_end_with_fake_claude():
    claude = bridge.fake_claude_client()
    answer = anyio.run(lambda: bridge.ask(claude, log=quiet))
    assert "degraded" in answer
    reqs = claude._fake_recorder.requests
    assert len(reqs) == 2
    assert reqs[0]["tools"][0]["name"] == "get_service_status"          # MCP tool reached Claude as a tool
    result = reqs[1]["messages"][2]["content"][0]
    assert result["type"] == "tool_result" and result["tool_use_id"] == "toolu_1"
    assert "840" in result["content"] and result["is_error"] is False


def test_no_key_in_source():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in os.listdir(here):
        if name.endswith((".py", ".md")):
            assert "sk-ant-api" not in open(os.path.join(here, name)).read()
