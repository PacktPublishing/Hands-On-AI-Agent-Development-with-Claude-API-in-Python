"""U29: a local MCP client over stdio.

Your Python process is the MCP client. It spawns readonly_fs_server.py,
speaks the protocol on stdin/stdout, lists the read-only tools, and
reads ranger_probe_bulletin.md. A path that tries to walk out of the
MCP root is rejected.

This lecture stays offline. There is no Anthropic API call and no
API key. When you later hook the same session up to Claude, the
official extra is: pip install "anthropic[mcp]" (Python 3.10+).
That is a later lecture. Today we use the mcp package only.

Run the lecture demo from the solution folder:
    python local_stdio.py demo
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from mcp import ClientSession, StdioServerParameters, stdio_client

from mcp_paths import (
    ACCEPTANCE_PHRASE,
    ALEX_MEMORY_TEXT,
    BULLETIN_NAME,
    TRAVERSAL_REQUEST,
    PathRejected,
)

LAB_ROOT = Path(__file__).resolve().parent
SERVER_PY = LAB_ROOT / "readonly_fs_server.py"
DEFAULT_ROOT = LAB_ROOT / "data" / "mcp_sources"


def _text_of(result) -> str:
    """Join text blocks from a CallToolResult."""
    parts: list[str] = []
    for block in result.content or []:
        text = getattr(block, "text", None)
        if text:
            parts.append(text)
    return "\n".join(parts)


def _raise_if_rejected(result, context: str) -> str:
    """Return tool text, or raise PathRejected when the server refused."""
    text = _text_of(result)
    if result.is_error:
        lowered = text.lower()
        if "absolute" in lowered:
            raise PathRejected("absolute path")
        if "symlink" in lowered:
            raise PathRejected("symlink escape")
        if "traversal" in lowered or "rejected" in lowered:
            raise PathRejected("path traversal")
        raise PathRejected(text or context)
    return text


@asynccontextmanager
async def connect_session(root: Path) -> AsyncIterator[ClientSession]:
    """Spawn the read-only server over stdio and initialize a ClientSession.

    TODO: build StdioServerParameters for SERVER_PY with --root set to
    the resolved root, open stdio_client, create a ClientSession, call
    initialize(), and yield the session. Keep both context managers
    open for the life of the session.
    """
    raise NotImplementedError("TODO: implement connect_session")
    yield  # pragma: no cover — keeps this an async generator


async def list_tool_names(session: ClientSession) -> list[str]:
    """Return the tool names advertised by the server."""
    result = await session.list_tools()
    return [tool.name for tool in result.tools]


async def list_dir(session: ClientSession, path: str = ".") -> list[str]:
    """Call list_dir and return entry names."""
    result = await session.call_tool("list_dir", {"path": path})
    text = _raise_if_rejected(result, f"list_dir {path}")
    return [line for line in text.splitlines() if line]


async def read_file(session: ClientSession, path: str) -> str:
    """Call read_file and return the file text, or raise PathRejected.

    TODO: call session.call_tool("read_file", {"path": path}) and pass
    the result through _raise_if_rejected so a refused path becomes
    PathRejected and a successful read returns the file text.
    """
    raise NotImplementedError("TODO: implement read_file")


async def run_demo(root: Path) -> int:
    """Spawn, list tools, read the bulletin, and refuse traversal."""
    root = Path(root).resolve()
    print(f"MCP root: {root}")
    async with connect_session(root) as session:
        tools = await list_tool_names(session)
        print("tools:", ", ".join(tools))

        names = await list_dir(session, ".")
        print("root listing:")
        for name in names:
            print(f"  {name}")
        if any(token in " ".join(names).lower() for token in ("users", "alex", "memories", "citations")):
            print("ERROR: listing leaked a path outside the MCP root", file=sys.stderr)
            return 1

        text = await read_file(session, BULLETIN_NAME)
        print(f"read {BULLETIN_NAME}:")
        print(text.rstrip())
        if ACCEPTANCE_PHRASE not in text:
            print("ERROR: bulletin did not contain the acceptance phrase", file=sys.stderr)
            return 1

        try:
            leaked = await read_file(session, TRAVERSAL_REQUEST)
        except PathRejected as exc:
            print(f"traversal {TRAVERSAL_REQUEST}: rejected ({exc})")
        else:
            print("ERROR: traversal was not rejected", file=sys.stderr)
            if ALEX_MEMORY_TEXT in leaked:
                print("ERROR: traversal leaked Alex's memory", file=sys.stderr)
            return 1
    return 0


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="U29 local MCP client (stdio)")
    parser.add_argument("command", nargs="?", default="demo", choices=["demo"])
    parser.add_argument(
        "--root",
        default=str(DEFAULT_ROOT),
        help="Directory the server is rooted at (default: data/mcp_sources)",
    )
    args = parser.parse_args(argv)
    raise SystemExit(asyncio.run(run_demo(Path(args.root))))


if __name__ == "__main__":
    main()
