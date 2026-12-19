## Bridge MCP to Claude Tool Use

Your app is the MCP host. This exercise is the four small functions that sit between an MCP server and Claude. Everything works on plain dicts, so the tests run offline: no API key, no network, standard library only. You don't need to install the MCP SDK.

Complete the four functions in `exercise.py`.

### 1. `to_claude_tools(mcp_tools)`

MCP `tools/list` entries (`{"name", "description", "inputSchema"}`) become Claude tool definitions (`{"name", "description", "input_schema"}`). A missing description becomes `""`.

### 2. `to_tool_result(tool_use_id, mcp_result)`

An MCP `tools/call` result (`{"content": [...], "isError": bool}`) becomes a Claude `tool_result` block:

`{"type": "tool_result", "tool_use_id": ..., "content": <text>, "is_error": ...}`

Join the `text` items with `"\n"`, ignore other content types, and carry `isError` over as `is_error` (missing = `False`).

### 3. `pick_transport(config)`

A server config with `"command"` is `"stdio"`. One with an `"url"` is `"streamable-http"`. If it asks for `"transport": "sse"`, raise `ValueError` (HTTP+SSE is the legacy transport, replaced by Streamable HTTP in the 2025-03-26 spec). Anything else: `ValueError`.

### 4. `who_controls(primitive)`

- `"tools"` -> `"model"`
- `"resources"` -> `"application"`
- `"prompts"` -> `"user"`
- Unknown: `ValueError`

You're done when all eight tests pass.
