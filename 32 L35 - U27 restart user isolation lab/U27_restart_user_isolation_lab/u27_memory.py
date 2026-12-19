"""U27: Restart and user isolation.

U26 wrote MemoryRecord files under data/users/<id>/memories/. This
lecture wraps that store in MemoryStore.load so a new process can
reload the same application data root, and so Blair cannot list
Alex's files. If you accidentally pass Alex's folder as data_root
while user_id is blair, the load is refused.

Everything runs offline. No API key is used.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_DATA_ROOT = ROOT / "data"

CITATION_TEXT = "Alex prefers concise citations."
FORMAT_PREF = "bullet list"
FORMAT_TEXT = "Please always format travel answers as a bullet list."
RELOAD_ENV = "U27_RELOAD"


class PathRejected(ValueError):
    """Raised when a memory path is not allowed under the per-user root."""


class DataRootRejected(ValueError):
    """Raised when data_root is a per-user folder, not the application data root."""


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
    if len(requested) >= 2 and requested[1] == ":" and requested[0].isalpha():
        return True
    return False


def _path_components(requested: str) -> list[str]:
    return [part for part in requested.replace("\\", "/").split("/") if part not in ("", ".")]


def resolve_memory_path(user_id: str, requested: str, data_root: str | Path) -> Path:
    """Resolve a memory path under the per-user root, or raise PathRejected.

    Refusals:
      - ".." as any path component (traversal), even if it would stay inside
      - absolute paths
      - a resolved location that is not under the user's memories root
        (symlink escapes, including links that point at another user)

    On success, the returned path is resolved and sits under
    data/users/<id>/memories/.
    """
    if not isinstance(requested, str) or not requested or requested.strip() == "":
        raise PathRejected("path is required")
    if requested.startswith("~"):
        raise PathRejected("absolute path")
    if _is_absolute_request(requested):
        raise PathRejected("absolute path")
    if ".." in _path_components(requested) or requested.startswith(".."):
        raise PathRejected("path traversal")

    root = user_memories_root(user_id, data_root).resolve()
    candidate = root
    for part in _path_components(requested):
        candidate = candidate / part
    resolved = candidate.resolve()
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise PathRejected("symlink escape") from exc
    return resolved


def write_memory(
    user_id: str,
    requested: str,
    record: MemoryRecord,
    data_root: str | Path,
) -> Path:
    """Write a MemoryRecord as JSON under the per-user root.

    Resolves the path first. If resolve raises PathRejected, nothing is
    written. Returns the resolved path that was written.
    """
    if not isinstance(record, MemoryRecord):
        raise TypeError("record must be a MemoryRecord")
    path = resolve_memory_path(user_id, requested, data_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = record_to_dict(record)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def load_memories(user_id: str, data_root: str | Path) -> list[MemoryRecord]:
    """Load JSON memory files under the user's root.

    Missing folders are an empty list. Files that escape the root after
    following symlinks are skipped. Expired records are still returned;
    filtering on expires_at is U28.
    """
    root = user_memories_root(user_id, data_root)
    if not root.exists():
        return []
    root_resolved = root.resolve()
    records: list[MemoryRecord] = []
    for path in sorted(root.rglob("*.json")):
        if not path.is_file():
            continue
        try:
            resolved = path.resolve()
            resolved.relative_to(root_resolved)
        except (ValueError, OSError):
            continue
        try:
            data = json.loads(resolved.read_text(encoding="utf-8"))
            records.append(record_from_dict(data))
        except (OSError, ValueError):
            continue
    return records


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
    """Offline stand-in for a model reply. No network, no API key."""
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
        return str(path.resolve().relative_to(Path(data_root).resolve()))
    except ValueError:
        return str(path)


def _parts_of(path: str | Path) -> tuple[str, ...]:
    p = Path(path)
    try:
        if p.exists():
            return p.resolve().parts
    except OSError:
        pass
    try:
        return p.resolve().parts
    except OSError:
        return p.parts

def looks_like_user_memories_root(path: str | Path) -> bool:
    """EXERCISE (1): return True if path is a per-user folder, not the app data root.

    Treat a path as a per-user folder when (after resolve, following
    symlinks) it ends with users/<id> or users/<id>/memories, where <id>
    is a single valid user id. The application data root ("data/") must
    return False.
    """
    # TODO: inspect the resolved path parts and return True only for a
    # per-user folder (users/<id> or users/<id>/memories).
    raise NotImplementedError("looks_like_user_memories_root")

class MemoryStore:
    """A memory store bound to one user under the application data root.

    Always derive the user folder from (data_root, user_id):
    data_root/users/<id>/memories/. Do not accept a per-user folder as
    data_root. Go through MemoryStore.load so that check runs.
    """

    def __init__(self, user_id: str, data_root: str | Path):
        self.user_id = validate_user_id(user_id)
        self.data_root = Path(data_root)
        self.memories_root = user_memories_root(self.user_id, self.data_root)

    def write(self, requested: str, record: MemoryRecord) -> Path:
        """Write a MemoryRecord under this user's memories folder."""
        return write_memory(self.user_id, requested, record, self.data_root)

    @classmethod
    def load(cls, user_id: str, data_root: str | Path) -> "MemoryStore":
        """EXERCISE (2): bind a store to (user_id, data_root).

        If data_root is a per-user folder (see looks_like_user_memories_root),
        raise DataRootRejected and do not list any files. Otherwise return a
        MemoryStore whose memories_root is data_root/users/<user_id>/memories/.
        """
        # TODO: reject a per-user folder as data_root, then return cls(...).
        raise NotImplementedError("MemoryStore.load")

    def list_memories(self) -> list[MemoryRecord]:
        """EXERCISE (3): return this user's MemoryRecord values.

        A missing folder is []. Do not return another user's files.
        Do not filter on expires_at — that is U28.
        """
        # TODO: load only this user's records from disk.
        raise NotImplementedError("MemoryStore.list_memories")

def _record(text: str, created_at: str | None = None) -> MemoryRecord:
    return MemoryRecord(
        text=text,
        source="chat",
        created_at=created_at or utc_now(),
        expires_at=None,
    )


def run_reload_phase(data_root: Path) -> str:
    """Child process: load the same data root after process 1 has quit."""
    lines = [
        "=== Process 2: fresh Python process, same data root ===",
        f"Data root: {data_root}",
        "",
    ]
    alex = MemoryStore.load("alex", data_root)
    alex_records = alex.list_memories()
    lines.append("MemoryStore.load(user_id='alex', data_root=data)")
    lines.append(f"  listed {len(alex_records)} record" + ("" if len(alex_records) == 1 else "s"))
    for rec in alex_records:
        lines.append(f"  - {rec.text}")
    texts = [rec.text for rec in alex_records]
    lines.append(
        "  Alex's preference present: yes"
        if CITATION_TEXT in texts
        else "  Alex's preference present: no"
    )
    turn = "What citation style does Alex prefer?"
    reply = mock_reply([{"role": "user", "content": turn}], records=alex_records)
    lines.append(f"  User: {turn}")
    lines.append(f"  Assistant: {reply}")
    lines.append("")

    blair = MemoryStore.load("blair", data_root)
    blair_records = blair.list_memories()
    lines.append("MemoryStore.load(user_id='blair', data_root=data)")
    lines.append(f"  listed {len(blair_records)} record" + ("" if len(blair_records) == 1 else "s"))
    for rec in blair_records:
        lines.append(f"  - {rec.text}")
    blair_has_alex = any(CITATION_TEXT == rec.text for rec in blair_records)
    lines.append(
        "  Blair cannot list Alex's files: yes"
        if not blair_has_alex
        else "  Blair cannot list Alex's files: no"
    )
    lines.append("")
    return "\n".join(lines) + "\n"


def run_failure_case(data_root: Path) -> str:
    """Required failure case: pass Alex's root when user_id=blair."""
    lines = [
        "=== Failure case: pass Alex's root with user_id=blair ===",
    ]
    alex_root = user_memories_root("alex", data_root)
    lines.append(f"data_root given: {_rel(alex_root, data_root)}")
    lines.append("MemoryStore.load(user_id='blair', data_root=<alex's memories folder>)")
    listed = None
    try:
        store = MemoryStore.load("blair", alex_root)
        listed = store.list_memories()
        lines.append("  Unexpected: load was accepted")
        lines.append(f"  listed {len(listed)} record" + ("" if len(listed) == 1 else "s"))
    except DataRootRejected as exc:
        lines.append(f"  Rejected: DataRootRejected")
        lines.append(f"  reason: {exc}")
    except Exception as exc:  # pragma: no cover - demo diagnostics
        lines.append(f"  Rejected: {type(exc).__name__}: {exc}")
    alex_listed = bool(listed) and any(CITATION_TEXT == rec.text for rec in listed)
    lines.append("  Alex's files listed: yes" if alex_listed else "  Alex's files listed: no")
    lines.append("")
    return "\n".join(lines) + "\n"


def run_restart_demo(data_root: str | Path | None = None) -> str:
    """Required lecture demo: write Alex, quit, reload in a new process,
    list as Blair, then refuse Alex's folder as data_root.
    """
    data_root = Path(data_root) if data_root else DEFAULT_DATA_ROOT
    if os.environ.get(RELOAD_ENV) == "1":
        return run_reload_phase(data_root)

    data_root.mkdir(parents=True, exist_ok=True)
    created_at = utc_now()
    lines = [
        "U27 restart and user isolation demo",
        f"Data root: {data_root}",
        "",
        "=== Process 1: write Alex's preference ===",
    ]
    store = MemoryStore.load("alex", data_root)
    citation = _record(CITATION_TEXT, created_at)
    citation_path = store.write("citations.json", citation)
    lines.append("Wrote MemoryRecord for user=alex")
    lines.append(f"  path: {_rel(citation_path, data_root)}")
    lines.append(f"  text: {citation.text}")
    lines.append(f"  source: {citation.source}")
    lines.append(f"  created_at: {citation.created_at}")
    lines.append("  expires_at: none")
    lines.append("")
    fmt = _record(FORMAT_TEXT, created_at)
    format_path = store.write("format.json", fmt)
    lines.append("Wrote the U25 format preference for user=alex")
    lines.append(f"  path: {_rel(format_path, data_root)}")
    lines.append(f"  text: {fmt.text}")
    lines.append("")
    lines.append("Process 1 is quitting. History in this process is gone.")
    lines.append("")

    env = os.environ.copy()
    env[RELOAD_ENV] = "1"
    result = subprocess.run(
        [
            sys.executable,
            str(Path(__file__).resolve()),
            "demo",
            "--data-root",
            str(data_root),
        ],
        cwd=str(ROOT),
        env=env,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        lines.append("Process 2 failed.")
        if result.stderr:
            lines.append(result.stderr.rstrip())
        if result.stdout:
            lines.append(result.stdout.rstrip())
        return "\n".join(lines) + "\n"

    lines.append(result.stdout.rstrip())
    lines.append("")
    lines.append(run_failure_case(data_root).rstrip())
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="U27 restart and user isolation lab (offline, no API key)."
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="demo",
        choices=["demo", "reload"],
        help="run the restart and isolation demo (default)",
    )
    parser.add_argument(
        "--data-root",
        default=None,
        help="override the data/ folder (tests use a temp directory)",
    )
    args = parser.parse_args(argv)
    data_root = Path(args.data_root) if args.data_root else DEFAULT_DATA_ROOT
    if args.command == "reload" or os.environ.get(RELOAD_ENV) == "1":
        sys.stdout.write(run_reload_phase(data_root))
        return 0
    sys.stdout.write(run_restart_demo(data_root=data_root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
