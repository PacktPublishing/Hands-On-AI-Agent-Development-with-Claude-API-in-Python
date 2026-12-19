**to_claude_tools** maps an MCP tool listing 1:1 onto a Claude tool definition. Only the key name changes (`inputSchema` -> `input_schema`). A missing description becomes `""`. Claude still asks with `tool_use`; your host forwards that to the server with `tools/call`.

**to_tool_result** joins the text items from the MCP result, ignores other content types, and carries `isError` over as `is_error`, so Claude can recover instead of the loop crashing. A missing `isError` is `False`.

**pick_transport** returns `"stdio"` for a local subprocess (`command`) and `"streamable-http"` for a remote server (`url`). HTTP+SSE was replaced in the 2025-03-26 spec, so a config that asks for `"transport": "sse"` raises `ValueError`.

**who_controls** is the split: tools are model-controlled (Claude decides to call them), resources are application-driven (your app decides what to attach), and prompts are user-controlled (a user picks the template). Unknown primitives raise `ValueError`.
