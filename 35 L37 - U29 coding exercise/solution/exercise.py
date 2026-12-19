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
    """Return a resolved Path under root, or raise PathRejected."""
    if not isinstance(requested, str):
        raise PathRejected("invalid path")
    if is_absolute_request(requested):
        raise PathRejected("absolute path")
    if ".." in path_components(requested):
        raise PathRejected("path traversal")

    root_resolved = Path(root).resolve()
    if requested in ("", ".", "./"):
        candidate = root_resolved
    else:
        candidate = (root_resolved / requested).resolve()

    try:
        candidate.relative_to(root_resolved)
    except ValueError:
        raise PathRejected("symlink escape")
    return candidate


def list_mcp_dir(root, requested="."):
    """Return sorted entry names under a directory inside the MCP root."""
    target = resolve_mcp_path(root, requested)
    if target.is_file():
        return [target.name]
    if not target.exists():
        raise FileNotFoundError("not found: " + requested)

    root_resolved = Path(root).resolve()
    names = []
    for child in target.iterdir():
        try:
            child.resolve().relative_to(root_resolved)
        except ValueError:
            continue
        names.append(child.name)
    names.sort()
    return names


def read_mcp_file(root, requested):
    """Read a UTF-8 text file under the MCP root, or raise PathRejected."""
    target = resolve_mcp_path(root, requested)
    if not target.is_file():
        raise FileNotFoundError("not a file: " + requested)
    return target.read_text(encoding="utf-8")


def run_client(root):
    """Read ranger_probe_bulletin.md under root and return the text."""
    return read_mcp_file(root, BULLETIN_NAME)
