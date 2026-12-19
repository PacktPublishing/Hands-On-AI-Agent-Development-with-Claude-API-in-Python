"""A tiny, read-only MCP server for an IT ops team: one tool, one resource, one prompt.

It speaks MCP over stdio: the host (Claude Desktop, Claude Code, an IDE, or our own
client) launches this file as a subprocess and talks JSON-RPC over stdin/stdout.
No network, no API key.  Official MCP Python SDK (mcp 2.x: FastMCP is now MCPServer).

Run it inside the MCP Inspector:   mcp dev ops_server.py
Or let mcp_client_demo.py launch it for you.
"""
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("ops-status", instructions="Read-only status and runbooks for internal services.")

STATUS = {
    "payments": {"state": "degraded", "p95_ms": 840, "error_rate": 0.031, "since": "09:12 UTC"},
    "search":   {"state": "ok",       "p95_ms": 120, "error_rate": 0.001, "since": "yesterday"},
    "login":    {"state": "ok",       "p95_ms": 95,  "error_rate": 0.002, "since": "yesterday"},
}
RUNBOOKS = {
    "payments": "1. Check the card-processor status page.\n2. If error_rate > 2%, fail over to the backup processor.\n"
                "3. Post in #incidents every 30 minutes.",
    "search": "1. Restart the indexer.\n2. If p95 > 500 ms, scale the search pool by 2 nodes.",
    "login": "1. Check the identity provider.\n2. Roll back the last auth deploy if errors spiked after it.",
}


@mcp.tool()
def get_service_status(service: str) -> dict:
    """Current health of one internal service: state, p95 latency in ms, error rate, and since when.
    Services: payments, search, login."""
    if service not in STATUS:
        raise ToolError(f"Unknown service {service!r}. Known: {', '.join(sorted(STATUS))}.")
    return {"service": service, **STATUS[service]}


@mcp.resource("runbook://{service}")
def runbook(service: str) -> str:
    """The on-call runbook for one service."""
    return RUNBOOKS.get(service, f"No runbook for {service}.")


@mcp.prompt(title="Incident summary")
def incident_summary(service: str) -> str:
    """A reusable prompt template: summarize an incident for the status page."""
    return (f"Use get_service_status for {service} and the runbook://{service} resource. "
            "Write a 3-sentence status-page update: impact, what we're doing, next update time.")


if __name__ == "__main__":
    mcp.run()          # no argument = stdio transport
