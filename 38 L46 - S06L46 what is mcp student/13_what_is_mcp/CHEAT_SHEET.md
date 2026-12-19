# Cheat sheet: What is MCP (spec 2026-07-28, mcp 2.3.0, checked 22 Nov 2026)

**Roles**
- **Host**: the AI app (Claude Desktop, Claude Code, VS Code, Cursor). Not the model.
- **Client**: lives in the host; one connection per server.
- **Server**: a program that offers tools and data (local filesystem, GitHub, Sentry...).

**What a server offers**
| Primitive | What | Who controls it | Methods |
|---|---|---|---|
| Tools | functions to call | the model | `tools/list`, `tools/call` |
| Resources | data to read | the application | `resources/list`, `resources/read` |
| Prompts | reusable templates | the user | `prompts/list`, `prompts/get` |

**Transports**: **stdio** (host launches the server as a subprocess) and **Streamable HTTP** (remote; HTTP POST to one endpoint; OAuth). HTTP+SSE is legacy: replaced in the 2025-03-26 spec.

**A server (mcp 2.x: FastMCP is now MCPServer)**
```python
from mcp.server import MCPServer
mcp = MCPServer("ops-status")

@mcp.tool()
def get_service_status(service: str) -> dict:
    """Current health of one service."""           # docstring = description, hints = JSON Schema
    ...

if __name__ == "__main__":
    mcp.run()                                         # stdio by default
```
**A client**
```python
from mcp import Client, StdioServerParameters
async with Client(StdioServerParameters(command="python", args=["ops_server.py"])) as c:
    tools = (await c.list_tools()).tools
    result = await c.call_tool("get_service_status", {"service": "payments"})   # .content, .is_error
```
**MCP builds on tool use**: MCP tool -> `{"name", "description", "input_schema"}` for Claude; Claude's `tool_use` -> `tools/call`; result -> `tool_result` (`is_error` carries over).

**Two ways to connect Claude**: your own MCP client (any transport, local stdio too), or the Messages API **MCP connector** (beta; remote servers exposed over public HTTP; tools only). Either way: allowlist tools; server output is untrusted input.

**History**: open-sourced by Anthropic Nov 2024; donated to the Agentic AI Foundation (Linux Foundation) on Dec 9, 2025.

**Quiz (3 Qs)**
1. Is Claude Desktop a host, client or server? **Host.**
2. Which transport for a remote server today? **Streamable HTTP** (HTTP+SSE is legacy).
3. Does MCP replace tool use? **No. MCP tools reach Claude through tool use.**
