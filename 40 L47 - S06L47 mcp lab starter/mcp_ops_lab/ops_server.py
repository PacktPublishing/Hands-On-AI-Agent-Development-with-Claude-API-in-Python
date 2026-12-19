"""Lab: an IT-ops MCP server over stdio (official MCP Python SDK, mcp 2.x).

Your job (Tasks 2 and 3): register two tools, one resource and one prompt on `mcp`.
Run it in the MCP Inspector with:  mcp dev ops_server.py   (optional)
"""
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError  # noqa: F401  (you'll need it in check_disk)

mcp = MCPServer("ops-lab")

DISK_USED_PCT = {"web01": 93, "web02": 81, "db01": 47}
RUNBOOKS = {
    "disk": "Disk runbook: 1) Find the largest dirs with du -xh / | sort -h | tail. "
            "2) Rotate and compress logs in /var/log. 3) If still above 90%, page on-call.",
    "restart": "Restart runbook: drain the host from the load balancer, restart the service, re-add it.",
}


def disk_status(used_pct: int) -> str:
    # TODO (Task 2): "critical" at 90 or more, "warning" at 80 or more, otherwise "ok"
    raise NotImplementedError


# TODO (Task 2): register as an MCP tool with @mcp.tool()
def list_hosts() -> list[str]:
    """List the hosts this server can check, sorted by name."""
    raise NotImplementedError


# TODO (Task 2): register as an MCP tool with @mcp.tool()
def check_disk(host: str) -> dict:
    """Disk usage for one host: used_pct and a status of ok, warning (>= 80%) or critical (>= 90%)."""
    # Unknown host -> raise ToolError(...) so the client gets is_error=True instead of a crash.
    # Known host -> {"host": host, "used_pct": <int>, "status": disk_status(<int>)}
    raise NotImplementedError


# TODO (Task 3): register as a resource template with @mcp.resource("runbook://{topic}")
def runbook(topic: str) -> str:
    """An on-call runbook by topic (disk, restart)."""
    raise NotImplementedError


# TODO (Task 3): register as a prompt with @mcp.prompt(title="Triage a host")
def triage(host: str) -> str:
    """A reusable prompt: triage one host using the tools and the disk runbook."""
    # Return text that names the host and mentions check_disk and runbook://disk.
    raise NotImplementedError


if __name__ == "__main__":
    mcp.run()          # no argument = stdio
