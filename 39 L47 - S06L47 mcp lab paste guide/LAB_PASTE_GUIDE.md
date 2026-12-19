# LAB PASTE GUIDE: Lab: Build an MCP Server

Course 6004036, right after the replacement lecture "What is MCP (Model Context Protocol)" (and its examples zip + coding exercise). Pattern: lecture -> coding exercise / examples -> lab -> quiz.
Lab type: Practice lab (unscored). Environment: IT Ops > Linux (Ubuntu).
Starter upload: mcp_ops_udemy_linux.zip (no solution inside).
Solution: mcp_ops_udemy_linux_SOLUTION.zip. Use only if the builder has a separate solution field. If the builder takes a single zip, do NOT upload the solution; paste the walkthrough text below into the solution field instead.
Keep it as a DRAFT at Preview until Justin confirms the workspace launches (it needs `pip install` to reach PyPI once, then runs offline; Python 3.10+).

Each block below is plain text for one field.

==================================================================
FIELD: Lab title
==================================================================
Lab: Build an MCP Server

==================================================================
FIELD: Short description
==================================================================
Build a small IT-ops MCP server with the official MCP Python SDK, then write the client that launches it over stdio, the way Claude Desktop, Claude Code or an IDE does. You will register two tools, a resource and a prompt, return errors the protocol way, and call your server from Python. Everything runs locally, so no API key is needed.

==================================================================
FIELD: Learning objectives (one per line)
==================================================================
Register MCP tools with the official Python SDK (mcp 2.x, MCPServer) and let type hints define the JSON Schema.
Return a tool failure as an MCP error result (is_error) instead of crashing the server.
Expose a resource template (runbook://{topic}) and a reusable prompt template.
Launch a local MCP server over the stdio transport from a Python client and call its tools (tools/list, tools/call).
Explain who controls each primitive: tools are model-controlled, resources application-driven, prompts user-controlled.

==================================================================
FIELD: Lab overview / scenario
==================================================================
Your on-call team wants its AI assistant to check disk usage and pull up runbooks without anyone writing a custom integration for each app. MCP solves that: you build one server, and any MCP host can use it. In this lab you build that server and a client that talks to it over stdio. Once it works, an AI host can hand your tools to Claude as ordinary tool definitions: MCP builds on tool use, it doesn't replace it.

The lab folder contains:
- ops_server.py: the server you edit. It has the data (three hosts, two runbooks) and TODOs for two tools, one resource and one prompt.
- client.py: the client you edit. It launches ops_server.py as a subprocess and talks MCP over stdin/stdout.
- tests/test_lab.py: 9 checks. They fail until all TODOs are done.
- HINTS.txt: hints if you get stuck.

No API key is required. After pip install, nothing touches the network: the tests run the server in memory or as a local subprocess.

==================================================================
FIELD: Tasks (step by step, Ubuntu terminal)
==================================================================
Task 1: Set up the lab
1. Unzip the lab if it isn't already unzipped, then move into the folder:
   unzip -o mcp_ops_udemy_linux.zip
   cd mcp_ops_lab
2. Create and activate a virtual environment (Python 3.10 or newer):
   python3 -m venv .venv
   source .venv/bin/activate
3. Install the official MCP Python SDK and the test runner:
   pip install -r requirements.txt
4. Run the tests to see the starting point. All 9 fail, and that is expected:
   python3 -m pytest -q

Task 2: Register the tools
Open ops_server.py.
- Implement disk_status(used_pct): "critical" at 90 or more, "warning" at 80 or more, otherwise "ok".
- Put @mcp.tool() above list_hosts and make it return the host names, sorted.
- Put @mcp.tool() above check_disk. For an unknown host, raise ToolError("Unknown host ..."). For a known host, return {"host": host, "used_pct": <int>, "status": disk_status(<int>)}.
Then run:
   python3 -m pytest -q -k Task2

Task 3: Add a resource and a prompt
- Put @mcp.resource("runbook://{topic}") above runbook and return RUNBOOKS[topic] (or a short "No runbook" message).
- Put @mcp.prompt(title="Triage a host") above triage and return a prompt that names the host and mentions check_disk and runbook://disk.
Then run:
   python3 -m pytest -q -k Task3

Task 4: Write the stdio client
Open client.py. Implement:
- list_tool_names(): async with Client(SERVER) as client, return the names from await client.list_tools().
- check(host): call await client.call_tool("check_disk", {"host": host}), join the text of the result's text content, and return (result.is_error, text).
Then run everything and try it by hand:
   python3 -m pytest -q
   python3 client.py web01
Expected output:
   tools: ['check_disk', 'list_hosts']
   check_disk(web01) is_error=False
   {
     "host": "web01",
     "used_pct": 93,
     "status": "critical"
   }
Try python3 client.py mail99 to see an error result (is_error=True) instead of a crash. You're done when python3 -m pytest -q shows 9 passed.

==================================================================
FIELD: Hints
==================================================================
1. A function becomes an MCP tool when you decorate it: put @mcp.tool() on the line above def. The type hints (host: str) become the tool's JSON Schema, and the docstring becomes its description.
2. disk_status: check >= 90 first, then >= 80, otherwise "ok". The order matters.
3. check_disk: for an unknown host, raise ToolError("Unknown host ..."). The SDK turns it into a result with is_error=True, so the client (and Claude) can recover instead of crashing.
4. A resource template uses a URI with a placeholder: @mcp.resource("runbook://{topic}"). The {topic} part is passed to your function as the topic argument.
5. A prompt is a reusable template a user picks: @mcp.prompt(title="Triage a host"). Return a string that names the host and mentions check_disk and runbook://disk.
6. In client.py, Client(SERVER) launches ops_server.py as a subprocess and talks MCP over its stdin/stdout. Use it as: async with Client(SERVER) as client: ...
7. client.list_tools() returns a result whose .tools is a list; each tool has a .name.
8. client.call_tool("check_disk", {"host": host}) returns a result with .is_error and .content. Join the .text of the items whose .type is "text".
9. Don't print() inside the server: in a stdio server, stdout carries the protocol. Log to stderr if you need to.
10. Old tutorials import FastMCP from mcp.server.fastmcp. In mcp 2.x it's from mcp.server import MCPServer.

==================================================================
FIELD: Solution walkthrough
==================================================================
Task 2, tools:
disk_status checks the higher threshold first: if used_pct >= 90 return "critical"; if used_pct >= 80 return "warning"; else "ok". Decorate list_hosts and check_disk with @mcp.tool(). list_hosts returns sorted(DISK_USED_PCT). check_disk raises ToolError for an unknown host, otherwise returns the host, its used_pct and disk_status(used_pct).

Task 3, resource and prompt:
@mcp.resource("runbook://{topic}") registers a resource template; return RUNBOOKS.get(topic, "No runbook for ..."). @mcp.prompt(title="Triage a host") registers a prompt; return a string such as "Call check_disk for {host}. If it is not ok, follow runbook://disk and list the next 3 steps."

Task 4, stdio client:
Client(StdioServerParameters(command=sys.executable, args=["ops_server.py"])) launches the server as a subprocess. Inside async with, list_tools() gives .tools (use t.name) and call_tool() gives .is_error and .content.

Reference code (ops_server.py):
@mcp.tool()
def list_hosts() -> list[str]:
    """List the hosts this server can check, sorted by name."""
    return sorted(DISK_USED_PCT)


@mcp.tool()
def check_disk(host: str) -> dict:
    """Disk usage for one host: used_pct and a status of ok, warning (>= 80%) or critical (>= 90%)."""
    if host not in DISK_USED_PCT:
        raise ToolError(f"Unknown host {host!r}. Use list_hosts to see valid hosts.")
    used = DISK_USED_PCT[host]
    return {"host": host, "used_pct": used, "status": disk_status(used)}


@mcp.resource("runbook://{topic}")
def runbook(topic: str) -> str:
    """An on-call runbook by topic (disk, restart)."""
    return RUNBOOKS.get(topic, f"No runbook for {topic!r}.")


@mcp.prompt(title="Triage a host")
def triage(host: str) -> str:
    """A reusable prompt: triage one host using the tools and the disk runbook."""
    return f"Call check_disk for {host}. If it is not ok, follow runbook://disk and list the next 3 steps."

Reference code (client.py):
async def list_tool_names() -> list[str]:
    async with Client(SERVER) as client:
        return [t.name for t in (await client.list_tools()).tools]


async def check(host: str) -> tuple[bool, str]:
    async with Client(SERVER) as client:
        result = await client.call_tool("check_disk", {"host": host})
        text = "\n".join(c.text for c in result.content if c.type == "text")
        return bool(result.is_error), text

Common mistakes:
- Writing @mcp.tool without the parentheses.
- Returning an error string instead of raising ToolError, so is_error stays False.
- Checking >= 80 before >= 90, so 93% comes back as "warning".
- print() inside the server, which corrupts the stdio stream.
- Importing FastMCP from mcp.server.fastmcp (that was mcp 1.x).

==================================================================
FIELD: Setup / run command (if the builder asks for one)
==================================================================
cd mcp_ops_lab && python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt && python3 -m pytest -q
