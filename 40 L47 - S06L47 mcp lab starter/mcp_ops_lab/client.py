"""Lab: an MCP client that launches ops_server.py over stdio, like a host (Claude Desktop, an IDE) would.

Your job (Task 4): fill in list_tool_names() and check().
Run:  python3 client.py web01
"""
import os
import sys

import anyio
from mcp import Client, StdioServerParameters  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = StdioServerParameters(command=sys.executable, args=[os.path.join(HERE, "ops_server.py")])


async def list_tool_names() -> list[str]:
    """Launch the server over stdio and return its tool names (tools/list)."""
    # TODO (Task 4): async with Client(SERVER) as client: ... await client.list_tools() ...
    raise NotImplementedError


async def check(host: str) -> tuple[bool, str]:
    """Launch the server over stdio, call check_disk (tools/call), return (is_error, text)."""
    # TODO (Task 4): call_tool("check_disk", {"host": host}); join the text content; return (is_error, text)
    raise NotImplementedError


async def main(host: str) -> None:
    print("tools:", await list_tool_names())
    is_error, text = await check(host)
    print(f"check_disk({host}) is_error={is_error}")
    print(text)


if __name__ == "__main__":
    anyio.run(main, sys.argv[1] if len(sys.argv) > 1 else "web01")
