# Exercise: Bridge MCP to Claude tool use

**Goes with:** What is MCP. **Time:** 15 min. **Standard library only, no API key, no MCP install.**

Your app is the MCP host. Write the four small functions that sit between an MCP server and Claude:

1. `to_claude_tools(mcp_tools)`: MCP `tools/list` entries (`{"name", "description", "inputSchema"}`) become Claude tool definitions (`{"name", "description", "input_schema"}`). A missing description becomes `""`.
2. `to_tool_result(tool_use_id, mcp_result)`: an MCP `tools/call` result (`{"content": [...], "isError": bool}`) becomes a Claude `tool_result` block. Join the `text` items with `"\n"`, ignore other content types, and carry `isError` over as `is_error` (missing = `False`).
3. `pick_transport(config)`: a server config with `"command"` is `"stdio"`. One with an `"url"` is `"streamable-http"`. If it asks for `"transport": "sse"`, raise `ValueError` (HTTP+SSE is the legacy transport, replaced by Streamable HTTP in the 2025-03-26 spec). Anything else: `ValueError`.
4. `who_controls(primitive)`: `"tools"` -> `"model"`, `"resources"` -> `"application"`, `"prompts"` -> `"user"`. Unknown: `ValueError`.

```bash
cd exercise
python evaluate.py starter    # 8 tests, all fail
python evaluate.py solution   # 8/8 OK
```
