"""Be the MCP client: launch ops_server.py over stdio, discover what it offers, and use it.

No Claude and no API key here. This is the protocol on its own:
  tools/list -> tools/call,  resources/templates/list -> resources/read,  prompts/list -> prompts/get

Run:  python mcp_client_demo.py
"""
import os
import sys

import anyio
from mcp import Client, StdioServerParameters

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = StdioServerParameters(command=sys.executable, args=[os.path.join(HERE, "ops_server.py")])


async def main():
    async with Client(SERVER) as client:            # launches the server as a subprocess (stdio)
        print(f"Connected to {client.server_info.name!r}, protocol {client.protocol_version}\n")

        tools = (await client.list_tools()).tools
        print("TOOLS     ", [t.name for t in tools])
        templates = (await client.list_resource_templates()).resource_templates
        print("RESOURCES ", [r.uri_template for r in templates])
        prompts = (await client.list_prompts()).prompts
        print("PROMPTS   ", [p.name for p in prompts])

        result = await client.call_tool("get_service_status", {"service": "payments"})
        print("\ntools/call get_service_status(payments):")
        print(result.content[0].text)

        page = await client.read_resource("runbook://payments")
        print("\nresources/read runbook://payments:")
        print(page.contents[0].text)


if __name__ == "__main__":
    anyio.run(main)
