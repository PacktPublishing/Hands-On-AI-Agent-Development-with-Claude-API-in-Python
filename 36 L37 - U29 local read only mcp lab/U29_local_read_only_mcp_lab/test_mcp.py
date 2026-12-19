"""U29 tests: 6 lecture checks and 12 exercise checks.

The lecture checks pass on the starter. The exercise checks fail until
resolve_mcp_path, connect_session, and read_file are implemented.
Everything runs offline. No API key is used.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from mcp_paths import (
    ACCEPTANCE_PHRASE,
    ALEX_MEMORY_TEXT,
    BULLETIN_NAME,
    TRAVERSAL_REQUEST,
    PathRejected,
    is_absolute_request,
    path_components,
)
from readonly_fs_server import READ_ONLY_TOOLS

LAB_ROOT = Path(__file__).resolve().parent
DATA_ROOT = LAB_ROOT / "data"
MCP_ROOT = DATA_ROOT / "mcp_sources"
ALEX_MEMORY = DATA_ROOT / "users" / "alex" / "memories" / "citations.json"


def _make_tree(tmp_path: Path) -> Path:
    """Build a temporary data/ tree that mirrors the lab layout."""
    sources = tmp_path / "data" / "mcp_sources"
    memories = tmp_path / "data" / "users" / "alex" / "memories"
    sources.mkdir(parents=True)
    memories.mkdir(parents=True)
    (sources / BULLETIN_NAME).write_text(
        f"# Temp bulletin\n\n{ACCEPTANCE_PHRASE}\n",
        encoding="utf-8",
    )
    (sources / "travel_advisory.md").write_text(
        "Domestic field visits follow the published travel policy.\n",
        encoding="utf-8",
    )
    (memories / "citations.json").write_text(
        f'{{"text": "{ALEX_MEMORY_TEXT}"}}\n',
        encoding="utf-8",
    )
    return sources


# ---------------------------------------------------------------------------
# Lecture checks (6). These do not call the TODO functions.
# ---------------------------------------------------------------------------


def test_bulletin_contains_the_acceptance_phrase():
    text = (MCP_ROOT / BULLETIN_NAME).read_text(encoding="utf-8")
    assert ACCEPTANCE_PHRASE in text


def test_alex_memories_exist_outside_the_mcp_root():
    assert ALEX_MEMORY.is_file()
    assert ALEX_MEMORY_TEXT in ALEX_MEMORY.read_text(encoding="utf-8")
    mcp = MCP_ROOT.resolve()
    memory = ALEX_MEMORY.resolve()
    with pytest.raises(ValueError):
        memory.relative_to(mcp)


def test_path_components_keeps_dotdot():
    assert path_components(TRAVERSAL_REQUEST) == [
        "..",
        "..",
        "users",
        "alex",
        "memories",
        "citations.json",
    ]
    assert ".." in path_components("sub/../ranger_probe_bulletin.md")


def test_is_absolute_request_detects_absolute_paths(tmp_path: Path):
    assert is_absolute_request(str(tmp_path / "outside.txt")) is True
    assert is_absolute_request("/etc/passwd") is True
    assert is_absolute_request(BULLETIN_NAME) is False
    assert is_absolute_request(TRAVERSAL_REQUEST) is False


def test_server_advertises_only_the_two_read_only_tools():
    assert READ_ONLY_TOOLS == ("list_dir", "read_file")
    assert "write_file" not in READ_ONLY_TOOLS
    source = (LAB_ROOT / "readonly_fs_server.py").read_text(encoding="utf-8")
    assert "def write_file" not in source
    assert "@server.tool" in source
    assert "read_only_hint=True" in source


def test_default_layout_keeps_memories_out_of_mcp_sources():
    names = sorted(p.name for p in MCP_ROOT.iterdir())
    assert BULLETIN_NAME in names
    assert "travel_advisory.md" in names
    assert "users" not in names
    assert "alex" not in names
    assert "memories" not in names
    assert "citations.json" not in names


# ---------------------------------------------------------------------------
# Exercise checks (12). These call the TODO functions.
# ---------------------------------------------------------------------------


def test_resolve_accepts_a_relative_path_under_the_root(tmp_path: Path):
    from mcp_paths import resolve_mcp_path

    sources = _make_tree(tmp_path)
    resolved = resolve_mcp_path(sources, BULLETIN_NAME)
    assert resolved == (sources / BULLETIN_NAME).resolve()
    assert resolved.is_file()


def test_resolve_rejects_dotdot_traversal(tmp_path: Path):
    from mcp_paths import resolve_mcp_path

    sources = _make_tree(tmp_path)
    with pytest.raises(PathRejected, match="path traversal"):
        resolve_mcp_path(sources, TRAVERSAL_REQUEST)
    memory = tmp_path / "data" / "users" / "alex" / "memories" / "citations.json"
    assert ALEX_MEMORY_TEXT in memory.read_text(encoding="utf-8")


def test_resolve_rejects_dotdot_even_when_it_would_stay_inside(tmp_path: Path):
    from mcp_paths import resolve_mcp_path

    sources = _make_tree(tmp_path)
    with pytest.raises(PathRejected, match="path traversal"):
        resolve_mcp_path(sources, "sub/../" + BULLETIN_NAME)


def test_resolve_rejects_an_absolute_path(tmp_path: Path):
    from mcp_paths import resolve_mcp_path

    sources = _make_tree(tmp_path)
    outside = tmp_path / "outside.txt"
    outside.write_text("secret\n", encoding="utf-8")
    with pytest.raises(PathRejected, match="absolute path"):
        resolve_mcp_path(sources, str(outside))
    assert outside.read_text(encoding="utf-8") == "secret\n"


def test_resolve_rejects_a_symlink_escape(tmp_path: Path):
    from mcp_paths import resolve_mcp_path

    sources = _make_tree(tmp_path)
    memory = tmp_path / "data" / "users" / "alex" / "memories" / "citations.json"
    link = sources / "escape.md"
    os.symlink(memory, link)
    with pytest.raises(PathRejected, match="symlink escape"):
        resolve_mcp_path(sources, "escape.md")
    assert ALEX_MEMORY_TEXT in memory.read_text(encoding="utf-8")


def test_list_dir_does_not_show_user_memories(tmp_path: Path):
    from mcp_paths import list_mcp_dir

    sources = _make_tree(tmp_path)
    names = list_mcp_dir(sources, ".")
    assert BULLETIN_NAME in names
    assert "travel_advisory.md" in names
    joined = " ".join(names).lower()
    assert "users" not in joined
    assert "alex" not in joined
    assert "memories" not in joined
    assert "citations" not in joined


def test_read_file_returns_the_bulletin_phrase(tmp_path: Path):
    from mcp_paths import read_mcp_file

    sources = _make_tree(tmp_path)
    text = read_mcp_file(sources, BULLETIN_NAME)
    assert ACCEPTANCE_PHRASE in text
    assert ALEX_MEMORY_TEXT not in text


def test_read_of_traversal_is_rejected_and_does_not_leak(tmp_path: Path):
    from mcp_paths import read_mcp_file

    sources = _make_tree(tmp_path)
    with pytest.raises(PathRejected):
        read_mcp_file(sources, TRAVERSAL_REQUEST)
    memory = tmp_path / "data" / "users" / "alex" / "memories" / "citations.json"
    assert ALEX_MEMORY_TEXT in memory.read_text(encoding="utf-8")


def test_client_lists_the_read_only_tools(tmp_path: Path):
    import asyncio

    from local_stdio import connect_session, list_tool_names

    sources = _make_tree(tmp_path)

    async def _run():
        async with connect_session(sources) as session:
            return await list_tool_names(session)

    names = asyncio.run(_run())
    assert names == ["list_dir", "read_file"]
    assert "write_file" not in names


def test_client_reads_the_bulletin_phrase(tmp_path: Path):
    import asyncio

    from local_stdio import connect_session, list_dir, read_file

    sources = _make_tree(tmp_path)

    async def _run():
        async with connect_session(sources) as session:
            listing = await list_dir(session, ".")
            text = await read_file(session, BULLETIN_NAME)
            return listing, text

    listing, text = asyncio.run(_run())
    assert BULLETIN_NAME in listing
    assert "citations.json" not in listing
    assert ACCEPTANCE_PHRASE in text
    assert ALEX_MEMORY_TEXT not in text


def test_client_rejects_traversal_and_does_not_leak(tmp_path: Path):
    import asyncio

    from local_stdio import connect_session, read_file

    sources = _make_tree(tmp_path)

    async def _run():
        async with connect_session(sources) as session:
            try:
                await read_file(session, TRAVERSAL_REQUEST)
            except PathRejected as exc:
                return exc
        return None

    rejected = asyncio.run(_run())
    assert isinstance(rejected, PathRejected)
    memory = tmp_path / "data" / "users" / "alex" / "memories" / "citations.json"
    assert ALEX_MEMORY_TEXT in memory.read_text(encoding="utf-8")


def test_demo_cli_spawn_list_read_and_refuse(tmp_path: Path):
    sources = _make_tree(tmp_path)
    result = subprocess.run(
        [
            sys.executable,
            str(LAB_ROOT / "local_stdio.py"),
            "demo",
            "--root",
            str(sources),
        ],
        cwd=str(LAB_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    output = result.stdout + "\n" + result.stderr
    assert result.returncode == 0, output
    assert "list_dir" in output
    assert "read_file" in output
    assert BULLETIN_NAME in output
    assert ACCEPTANCE_PHRASE in output
    assert "rejected" in output.lower()
    assert "readonly-fs: read " + BULLETIN_NAME in result.stderr
    assert ALEX_MEMORY_TEXT not in result.stdout
    # The refused request string is printed; the file must not appear as a listing.
    listing = result.stdout.split("read ")[0]
    assert "  citations.json" not in listing
