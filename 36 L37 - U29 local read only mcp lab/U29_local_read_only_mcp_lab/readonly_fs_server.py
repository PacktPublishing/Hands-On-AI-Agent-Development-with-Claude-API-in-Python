"""U29: a local read-only MCP server over stdio.

The server is rooted at data/mcp_sources/ (or --root). It exposes two
tools, list_dir and read_file, both annotated readOnlyHint=true. There
is no write tool. Path policy lives in mcp_paths.py and is enforced
on every call.

Logs go to stderr only. stdout is reserved for the MCP protocol.
Run: python readonly_fs_server.py --root data/mcp_sources
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from mcp_paths import PathRejected, list_mcp_dir, read_mcp_file

READ_ONLY_TOOLS = ("list_dir", "read_file")
READ_ONLY_ANNOTATIONS = ToolAnnotations(
    read_only_hint=True,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=False,
)

LAB_ROOT = Path(__file__).resolve().parent
DEFAULT_ROOT = LAB_ROOT / "data" / "mcp_sources"


def build_server(root: Path) -> MCPServer:
    """Return a read-only filesystem MCP server rooted at root."""
    root = Path(root).resolve()
    server = MCPServer(
        name="readonly-fs",
        title="U29 local read-only MCP",
        instructions=(
            "Read-only file tools rooted at the mcp_sources directory. "
            "Paths that leave that root are rejected."
        ),
        log_level="WARNING",
    )

    @server.tool(
        name="list_dir",
        description=(
            "List entries under a path inside the MCP root. "
            "The default path '.' lists the root itself. "
            "Paths that leave the root are rejected."
        ),
        annotations=READ_ONLY_ANNOTATIONS,
    )
    def list_dir(path: str = ".") -> str:
        try:
            names = list_mcp_dir(root, path)
        except PathRejected as exc:
            raise ToolError(f"path rejected: {exc}") from exc
        print(f"readonly-fs: list {path}", file=sys.stderr, flush=True)
        return "\n".join(names)

    @server.tool(
        name="read_file",
        description=(
            "Read a UTF-8 text file inside the MCP root. "
            "Paths that leave the root are rejected."
        ),
        annotations=READ_ONLY_ANNOTATIONS,
    )
    def read_file(path: str) -> str:
        try:
            text = read_mcp_file(root, path)
        except PathRejected as exc:
            raise ToolError(f"path rejected: {exc}") from exc
        print(f"readonly-fs: read {path}", file=sys.stderr, flush=True)
        return text

    return server


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="U29 read-only MCP server (stdio)")
    parser.add_argument(
        "--root",
        default=str(DEFAULT_ROOT),
        help="Directory the server is rooted at (default: data/mcp_sources)",
    )
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"readonly-fs: root does not exist: {root}", file=sys.stderr)
        sys.exit(2)
    build_server(root).run(transport="stdio")


if __name__ == "__main__":
    main()
