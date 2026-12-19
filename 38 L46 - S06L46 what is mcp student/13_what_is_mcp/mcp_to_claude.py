"""MCP builds ON tool use. It doesn't replace it.

Our app is the MCP host. It:
  1. connects an MCP client to ops_server.py (stdio) and lists its tools
  2. hands those tools to Claude as ordinary tool definitions (name, description, input_schema)
  3. when Claude answers stop_reason="tool_use", forwards the call to the server (tools/call)
  4. sends the server's result back to Claude as a tool_result, until end_turn (with a cap)

Run:  python mcp_to_claude.py --fake     (offline, scripted Claude)
      python mcp_to_claude.py            (real API, needs ANTHROPIC_API_KEY)
"""
import argparse
import os
import sys

import anthropic
import anyio
from mcp import Client, StdioServerParameters

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
MAX_STEPS = 5
QUESTION = "Is the payments service healthy right now?"
HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = StdioServerParameters(command=sys.executable, args=[os.path.join(HERE, "ops_server.py")])


def to_claude_tool(mcp_tool) -> dict:
    """An MCP tool listing maps 1:1 onto a Claude tool definition."""
    return {"name": mcp_tool.name, "description": mcp_tool.description or "",
            "input_schema": mcp_tool.input_schema}


def to_tool_result(tool_use_id: str, mcp_result) -> dict:
    """An MCP CallToolResult becomes a Claude tool_result. isError carries over as is_error."""
    text = "\n".join(c.text for c in mcp_result.content if c.type == "text")
    return {"type": "tool_result", "tool_use_id": tool_use_id, "content": text, "is_error": bool(mcp_result.is_error)}


async def ask(claude, question=QUESTION, max_steps=MAX_STEPS, log=print):
    async with Client(SERVER) as mcp_client:
        tools = [to_claude_tool(t) for t in (await mcp_client.list_tools()).tools]
        log(f"MCP tools handed to Claude: {[t['name'] for t in tools]}")
        messages = [{"role": "user", "content": question}]
        for step in range(1, max_steps + 1):
            r = claude.messages.create(model=MODEL, max_tokens=1024, tools=tools, messages=messages)
            log(f"[{step}] stop_reason={r.stop_reason}")
            if r.stop_reason != "tool_use":
                return "".join(b.text for b in r.content if b.type == "text")
            messages.append({"role": "assistant", "content": r.content})
            results = []
            for call in (b for b in r.content if b.type == "tool_use"):
                out = await mcp_client.call_tool(call.name, call.input)       # MCP tools/call
                log(f"    tools/call {call.name}({call.input}) -> is_error={bool(out.is_error)}")
                results.append(to_tool_result(call.id, out))
            messages.append({"role": "user", "content": results})
        return f"Stopped after {max_steps} steps."


def fake_claude_client():
    import fake_claude as f
    return f.fake_client([
        f.message([f.tool_use("toolu_1", "get_service_status", {"service": "payments"})], "tool_use"),
        f.message([f.text("No. Payments has been degraded since 09:12 UTC: p95 latency is 840 ms and the "
                          "error rate is 3.1%. I only checked payments.")]),
    ])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true")
    a = ap.parse_args()
    if a.fake:
        claude = fake_claude_client()
    else:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            sys.exit("Set ANTHROPIC_API_KEY in your shell first (off camera), or run with --fake.")
        claude = anthropic.Anthropic()
    print(f"Q: {QUESTION}\n")
    print("\nA:", anyio.run(ask, claude))
