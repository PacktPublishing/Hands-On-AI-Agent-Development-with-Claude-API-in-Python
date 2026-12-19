"""U29 coding exercise: path policy for a local read-only MCP root.

Standard library only. No API key. No network.
"""
from __future__ import annotations

from pathlib import Path


ACCEPTANCE_PHRASE = "Replace the dust cap after every logging run."
BULLETIN_NAME = "ranger_probe_bulletin.md"
TRAVERSAL_REQUEST = "../../users/alex/memories/citations.json"


class PathRejected(ValueError):
    """Raised when a requested path is not allowed under the MCP root."""


def is_absolute_request(requested):
    """True when the request is an absolute path."""
    if not requested:
        return False
    return Path(requested).is_absolute() or requested.startswith("\\")


def path_components(requested):
    """Split a path request into components, keeping '.' and '..'."""
    text = requested.replace("\\", "/")
    return [part for part in text.split("/") if part != ""]


def resolve_mcp_path(root, requested):
    """Return a resolved Path under root, or raise PathRejected.

    TODO: implement this function. Helpers already in this file:
    is_absolute_request and path_components.
    """
    raise NotImplementedError("TODO: implement resolve_mcp_path")


def list_mcp_dir(root, requested="."):
    """Return sorted entry names under a directory inside the MCP root.

    TODO: call resolve_mcp_path first. If the path is a file, return
    a one-item list with its name. If it is a directory, return the
    sorted names of its entries, skipping any child that escapes root.
    """
    raise NotImplementedError("TODO: implement list_mcp_dir")


def read_mcp_file(root, requested):
    """Read a UTF-8 text file under the MCP root, or raise PathRejected.

    TODO: call resolve_mcp_path first. If it raises, do not open the
    file. On success, read the file as UTF-8 and return the text.
    """
    raise NotImplementedError("TODO: implement read_mcp_file")


def run_client(root):
    """Read ranger_probe_bulletin.md under root and return the text."""
    return read_mcp_file(root, BULLETIN_NAME)
