"""Solution: bridge MCP to Claude tool use."""

CONTROL = {"tools": "model", "resources": "application", "prompts": "user"}


def to_claude_tools(mcp_tools):
    return [{"name": t["name"], "description": t.get("description") or "", "input_schema": t["inputSchema"]}
            for t in mcp_tools]


def to_tool_result(tool_use_id, mcp_result):
    text = "\n".join(c["text"] for c in mcp_result.get("content", []) if c.get("type") == "text")
    return {"type": "tool_result", "tool_use_id": tool_use_id, "content": text,
            "is_error": bool(mcp_result.get("isError", False))}


def pick_transport(config):
    if config.get("transport") == "sse":
        raise ValueError("HTTP+SSE is the legacy transport; use Streamable HTTP")
    if "command" in config:
        return "stdio"
    if "url" in config:
        return "streamable-http"
    raise ValueError("config needs a command (stdio) or a url (Streamable HTTP)")


def who_controls(primitive):
    if primitive not in CONTROL:
        raise ValueError(f"unknown primitive {primitive!r}")
    return CONTROL[primitive]
