"""Path policy for the U29 read-only MCP server.

Every path the server reads or lists must resolve under the MCP root
(data/mcp_sources/ in this lab). Refuse "..", absolute paths, and
symlink escapes. The application owns this policy — a server
annotation such as readOnlyHint does not replace it.

Everything runs offline. No API key is used.
"""
from __future__ import annotations

from pathlib import Path


ACCEPTANCE_PHRASE = "Replace the dust cap after every logging run."
BULLETIN_NAME = "ranger_probe_bulletin.md"
TRAVERSAL_REQUEST = "../../users/alex/memories/citations.json"
ALEX_MEMORY_TEXT = "Alex prefers concise citations."


class PathRejected(ValueError):
    """Raised when a requested path is not allowed under the MCP root."""


def _is_absolute_request(requested: str) -> bool:
    """True when the request is an absolute path (POSIX or Windows)."""
    if not requested:
        return False
    return Path(requested).is_absolute() or requested.startswith("\\")


def _path_components(requested: str) -> list[str]:
    """Split a path request into components, keeping '.' and '..'."""
    # Path.parts drops a trailing slash and keeps a leading '/' as a
    # part on POSIX, so we split on both separators ourselves.
    text = requested.replace("\\", "/")
    return [part for part in text.split("/") if part != ""]


def is_absolute_request(requested: str) -> bool:
    """Public helper used by the exercise and the tests."""
    return _is_absolute_request(requested)


def path_components(requested: str) -> list[str]:
    """Public helper used by the exercise and the tests."""
    return _path_components(requested)


def resolve_mcp_path(root: Path, requested: str) -> Path:
    """Return a resolved Path under root, or raise PathRejected.

    Reject absolute paths. Reject ".." as any path component, even if
    the path would stay inside the root after normalizing. After
    following symlinks, reject any location that is not under root
    (including a link into data/users/...).

    TODO: implement this function. Helpers already in this file:
    is_absolute_request and path_components (and the private
    _is_absolute_request / _path_components aliases).
    """
    raise NotImplementedError("TODO: implement resolve_mcp_path")


def list_mcp_dir(root: Path, requested: str = ".") -> list[str]:
    """Return sorted entry names under a directory inside the MCP root.

    If the resolved path is a file, return a one-item list with its
    name. Skip any child whose resolved path escapes the root.
    """
    target = resolve_mcp_path(root, requested)
    if target.is_file():
        return [target.name]
    if not target.exists():
        raise FileNotFoundError(f"not found: {requested}")
    if not target.is_dir():
        raise PathRejected("not a directory")

    root_resolved = Path(root).resolve()
    names: list[str] = []
    for child in target.iterdir():
        try:
            child.resolve().relative_to(root_resolved)
        except ValueError:
            continue
        names.append(child.name)
    return sorted(names)


def read_mcp_file(root: Path, requested: str) -> str:
    """Read a UTF-8 text file under the MCP root, or raise PathRejected."""
    target = resolve_mcp_path(root, requested)
    if not target.is_file():
        raise FileNotFoundError(f"not a file: {requested}")
    return target.read_text(encoding="utf-8")
