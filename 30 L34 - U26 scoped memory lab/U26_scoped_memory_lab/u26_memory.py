"""U26: Writing memory under a per-user root.

Continue the U25 restart demo by actually writing a MemoryRecord under
data/users/<id>/memories/. Resolve every path first. Refuse "..",
absolute paths, and symlink escapes. The application owns storage and
policy — even if you later hook this up to a client-side memory tool.

Everything runs offline. No API key is used.
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_DATA_ROOT = ROOT / "data"

FORMAT_PREF = "bullet list"
CITATION_TEXT = "Alex prefers concise citations."
FORMAT_TEXT = "Please always format travel answers as a bullet list."


class PathRejected(ValueError):
    """Raised when a memory path is not allowed under the per-user root."""


@dataclass
class MemoryRecord:
    """One fact stored under a user's memories folder.

    expires_at may be None. Expiry behavior is U28; this lecture stores
    the field and does not filter on it.
    """

    text: str
    source: str
    created_at: str
    expires_at: str | None = None


def utc_now() -> str:
    """ISO-8601 UTC timestamp, second precision, with a Z suffix."""
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def record_to_dict(record: MemoryRecord) -> dict:
    """Serialize a MemoryRecord to a plain dict (all four fields)."""
    return asdict(record)


def record_from_dict(data: dict) -> MemoryRecord:
    """Build a MemoryRecord from a JSON object."""
    if not isinstance(data, dict):
        raise ValueError("memory file must contain a JSON object")
    return MemoryRecord(
        text=str(data.get("text") or ""),
        source=str(data.get("source") or ""),
        created_at=str(data.get("created_at") or ""),
        expires_at=data.get("expires_at"),
    )


def validate_user_id(user_id: str) -> str:
    """Return a safe user id, or raise PathRejected.

    A user id is a single path component. Slashes and ".." would let a
    caller move the root itself.
    """
    if not isinstance(user_id, str) or not user_id or user_id.strip() != user_id:
        raise PathRejected("invalid user id")
    if user_id in (".", ".."):
        raise PathRejected("invalid user id")
    if "/" in user_id or "\\" in user_id or ".." in user_id:
        raise PathRejected("invalid user id")
    return user_id


def user_memories_root(user_id: str, data_root: str | Path) -> Path:
    """Return data/users/<id>/memories/ (not created, not resolved)."""
    user_id = validate_user_id(user_id)
    return Path(data_root) / "users" / user_id / "memories"


def _is_absolute_request(requested: str) -> bool:
    if requested.startswith("/") or requested.startswith("\\"):
        return True
    if Path(requested).is_absolute():
        return True
    # Windows drive prefix, in case a path like C:\\... is pasted in.
    if len(requested) >= 2 and requested[1] == ":" and requested[0].isalpha():
        return True
    return False


def _path_components(requested: str) -> list[str]:
    return [part for part in requested.replace("\\", "/").split("/") if part not in ("", ".")]


def resolve_memory_path(user_id: str, requested: str, data_root: str | Path) -> Path:
    """EXERCISE (1): resolve a memory path under the per-user root.

    Return a resolved Path under data/users/<id>/memories/, or raise
    PathRejected. You can use user_memories_root(), _is_absolute_request(),
    and _path_components().

    Refusals:
      - ".." as any path component (traversal), even if it would stay inside
      - absolute paths
      - a resolved location that is not under the user's memories root
        (symlink escapes, including links that point at another user)

    On success, the returned path is resolved and sits under
    data/users/<id>/memories/.
    """
    # TODO: reject absolute paths, reject "..", resolve, then confirm the
    # result still sits under user_memories_root(user_id, data_root).
    raise NotImplementedError("resolve_memory_path")


def write_memory(
    user_id: str,
    requested: str,
    record: MemoryRecord,
    data_root: str | Path,
) -> Path:
    """EXERCISE (2): write a MemoryRecord as JSON under the per-user root.

    Call resolve_memory_path first. If it raises PathRejected, do not write
    anything. On success, write record_to_dict(record) as JSON and return
    the resolved path.
    """
    # TODO: resolve, then write the four-field JSON object, then return the path.
    raise NotImplementedError("write_memory")


def load_memories(user_id: str, data_root: str | Path) -> list[MemoryRecord]:
    """EXERCISE (3): load JSON memory files under the user's root.

    Return a list of MemoryRecord values (use record_from_dict). A missing
    folder is an empty list. Skip any file whose resolved path is not
    under the user root. Expired records are still returned; filtering
    on expires_at is U28.
    """
    # TODO: list *.json under the user root and return MemoryRecord values.
    raise NotImplementedError("load_memories")


def content_text(message):
    """Flatten a message's content to a lowercase string."""
    if not message:
        return ""
    content = message.get("content", "")
    if isinstance(content, str):
        return content
    parts = []
    for block in content or []:
        if isinstance(block, dict):
            parts.append(str(block.get("text") or block.get("content") or ""))
        else:
            parts.append(str(block))
    return " ".join(parts)


def prefs_from_memories(records: list[MemoryRecord]) -> dict:
    """Pull the demo preferences out of stored MemoryRecord text."""
    prefs = {}
    for record in records or []:
        text = (record.text or "").lower()
        if "bullet list" in text:
            prefs["format"] = FORMAT_PREF
        if "concise citations" in text:
            prefs["citations"] = "concise"
    return prefs


def mock_reply(messages, records=None):
    """Offline stand-in for a model reply. No network, no API key.

    After a restart, pass records loaded from the per-user store and an
    empty messages list. History from a process that already died is
    not consulted.
    """
    prefs = prefs_from_memories(records or [])
    last_user = ""
    for message in messages or []:
        if message.get("role") == "user":
            last_user = content_text(message)
    ask = last_user.lower()

    if "always format travel answers as a bullet list" in ask or (
        "please always" in ask and "bullet list" in ask
    ):
        return "Got it. I'll format travel answers as a bullet list."

    if "how should you format" in ask or "what format" in ask or "preferred format" in ask:
        if prefs.get("format") == FORMAT_PREF:
            return "Format travel answers as a bullet list."
        return "I don't have a saved preference for that."

    if "citation" in ask:
        if prefs.get("citations") == "concise":
            return CITATION_TEXT
        return "I don't have a saved preference for that."

    if prefs.get("format") == FORMAT_PREF:
        return "Format travel answers as a bullet list."
    return "I don't have a saved preference for that."


def _rel(path: Path, data_root: Path) -> str:
    try:
        return str(path.resolve().relative_to(data_root.resolve()))
    except ValueError:
        return str(path)


def run_scoped_demo(data_root: str | Path | None = None, user_id: str = "alex") -> str:
    """Required lecture demo: write under a per-user root, refuse escapes,
    then restart Python and load the store so the U25 preference survives.
    """
    data_root = Path(data_root) if data_root else DEFAULT_DATA_ROOT
    data_root.mkdir(parents=True, exist_ok=True)
    created_at = utc_now()
    lines = [
        "U26 scoped-memory demo",
        f"Data root: {data_root}",
        f"User: {user_id}",
        "",
        "=== Write MemoryRecord for alex ===",
    ]

    citation = MemoryRecord(
        text=CITATION_TEXT,
        source="chat",
        created_at=created_at,
        expires_at=None,
    )
    citation_path = write_memory(user_id, "citations.json", citation, data_root)
    lines.append(f"text: {citation.text}")
    lines.append(f"source: {citation.source}")
    lines.append(f"created_at: {citation.created_at}")
    lines.append("expires_at: none")
    lines.append(f"Wrote { _rel(citation_path, data_root) }")
    lines.append("")

    fmt = MemoryRecord(
        text=FORMAT_TEXT,
        source="chat",
        created_at=created_at,
        expires_at=None,
    )
    format_path = write_memory(user_id, "format.json", fmt, data_root)
    lines.append("=== Write the U25 format preference for alex ===")
    lines.append(f"text: {fmt.text}")
    lines.append(f"Wrote { _rel(format_path, data_root) }")
    lines.append("")

    lines.append("=== Path refusals (no write) ===")
    attempts = [
        ("../blair/memories/secret.md", "blair"),
        ("/etc/passwd", None),
    ]
    for requested, other_user in attempts:
        lines.append(f"As {user_id}, request: {requested}")
        try:
            resolve_memory_path(user_id, requested, data_root)
            lines.append("  Unexpected: path was accepted")
        except PathRejected as exc:
            lines.append(f"  Rejected: {exc}")
            lines.append("  File written: no")
        if other_user:
            other = user_memories_root(other_user, data_root) / "secret.md"
            lines.append(
                f"  {other_user}'s file exists: {'yes' if other.exists() else 'no'}"
            )
        lines.append("")

    # Symlink escape: a harmless-looking name that points outside the root.
    outside = data_root / "outside_secret.txt"
    outside.write_text("do not write here\n", encoding="utf-8")
    memories = user_memories_root(user_id, data_root)
    memories.mkdir(parents=True, exist_ok=True)
    link = memories / "escape.json"
    if link.exists() or link.is_symlink():
        link.unlink()
    link.symlink_to(outside)
    lines.append("=== Symlink escape (no write) ===")
    lines.append(f"Created a symlink escape.json -> {outside.name} (outside the user root)")
    lines.append(f"As {user_id}, request: escape.json")
    try:
        resolve_memory_path(user_id, "escape.json", data_root)
        lines.append("  Unexpected: path was accepted")
    except PathRejected as exc:
        lines.append(f"  Rejected: {exc}")
        lines.append("  File written: no")
    outside_text = outside.read_text(encoding="utf-8")
    lines.append(
        "  Outside file unchanged: yes"
        if outside_text == "do not write here\n"
        else "  Outside file unchanged: no"
    )
    if link.is_symlink():
        link.unlink()
    lines.append("")

    lines.append("=== Restarting Python, loading alex's scoped store ===")
    lines.append("(history discarded, store=data/users/alex/memories)")
    lines.append("")
    lines.append("=== Session 2 (fresh process, user=alex) ===")
    records = load_memories(user_id, data_root)
    session2 = []
    turn1 = "How should you format travel answers?"
    session2.append({"role": "user", "content": turn1})
    reply1 = mock_reply(session2, records=records)
    session2.append({"role": "assistant", "content": reply1})
    lines.append(f"User: {turn1}")
    lines.append(f"Assistant: {reply1}")
    lines.append("")
    turn2 = "What citation style does Alex prefer?"
    session2.append({"role": "user", "content": turn2})
    reply2 = mock_reply(session2, records=records)
    session2.append({"role": "assistant", "content": reply2})
    lines.append(f"User: {turn2}")
    lines.append(f"Assistant: {reply2}")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="U26 scoped-memory lab (offline, no API key)."
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="demo",
        choices=["demo", "write"],
        help="run the scoped-write and restart demo (default)",
    )
    parser.add_argument(
        "--data-root",
        default=None,
        help="override the data/ folder (tests use a temp directory)",
    )
    args = parser.parse_args(argv)
    data_root = Path(args.data_root) if args.data_root else DEFAULT_DATA_ROOT
    sys.stdout.write(run_scoped_demo(data_root=data_root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
