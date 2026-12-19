"""U27 coding exercise: restart and user isolation.

Offline. No API key. Completed solution.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


class PathRejected(ValueError):
    """Raised when a memory path is not allowed under the per-user root."""


class DataRootRejected(ValueError):
    """Raised when data_root is a per-user folder, not the application data root."""


@dataclass
class MemoryRecord:
    text: str
    source: str
    created_at: str
    expires_at: str | None = None


def record_to_dict(record):
    return asdict(record)


def record_from_dict(data):
    if not isinstance(data, dict):
        raise ValueError("memory file must contain a JSON object")
    return MemoryRecord(
        text=str(data.get("text") or ""),
        source=str(data.get("source") or ""),
        created_at=str(data.get("created_at") or ""),
        expires_at=data.get("expires_at"),
    )


def validate_user_id(user_id):
    if not isinstance(user_id, str) or not user_id or user_id.strip() != user_id:
        raise PathRejected("invalid user id")
    if user_id in (".", ".."):
        raise PathRejected("invalid user id")
    if "/" in user_id or "\\" in user_id or ".." in user_id:
        raise PathRejected("invalid user id")
    return user_id


def user_memories_root(user_id, data_root):
    """Return data/users/<id>/memories/ (not created, not resolved)."""
    user_id = validate_user_id(user_id)
    return Path(data_root) / "users" / user_id / "memories"


def _parts_of(path):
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


def is_absolute_request(requested):
    if requested.startswith("/") or requested.startswith("\\"):
        return True
    if Path(requested).is_absolute():
        return True
    if len(requested) >= 2 and requested[1] == ":" and requested[0].isalpha():
        return True
    return False


def path_components(requested):
    return [part for part in requested.replace("\\", "/").split("/") if part not in ("", ".")]


def resolve_memory_path(user_id, requested, data_root):
    if not isinstance(requested, str) or not requested or requested.strip() == "":
        raise PathRejected("path is required")
    if requested.startswith("~"):
        raise PathRejected("absolute path")
    if is_absolute_request(requested):
        raise PathRejected("absolute path")
    if ".." in path_components(requested) or requested.startswith(".."):
        raise PathRejected("path traversal")
    root = user_memories_root(user_id, data_root).resolve()
    candidate = root
    for part in path_components(requested):
        candidate = candidate / part
    resolved = candidate.resolve()
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise PathRejected("symlink escape") from exc
    return resolved


def write_memory(user_id, requested, record, data_root):
    if not isinstance(record, MemoryRecord):
        raise TypeError("record must be a MemoryRecord")
    path = resolve_memory_path(user_id, requested, data_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = record_to_dict(record)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def load_memories(user_id, data_root):
    root = user_memories_root(user_id, data_root)
    if not root.exists():
        return []
    root_resolved = root.resolve()
    records = []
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


def looks_like_user_memories_root(path):
    """Return True if path is a per-user folder, not the application data root."""
    if path is None or str(path).strip() == "":
        return False
    parts = _parts_of(path)
    if len(parts) >= 3 and parts[-1] == "memories" and parts[-3] == "users":
        try:
            validate_user_id(parts[-2])
            return True
        except PathRejected:
            return False
    if len(parts) >= 2 and parts[-2] == "users":
        try:
            validate_user_id(parts[-1])
            return True
        except PathRejected:
            return False
    return False


class MemoryStore:
    """A memory store bound to one user under the application data root."""

    def __init__(self, user_id, data_root):
        self.user_id = validate_user_id(user_id)
        self.data_root = Path(data_root)
        self.memories_root = user_memories_root(self.user_id, self.data_root)

    @classmethod
    def load(cls, user_id, data_root):
        """Bind a store to (user_id, data_root), or raise DataRootRejected."""
        if looks_like_user_memories_root(data_root):
            raise DataRootRejected(
                "data_root must be the application data root, not a per-user memories folder"
            )
        return cls(user_id, data_root)

    def write(self, requested, record):
        return write_memory(self.user_id, requested, record, self.data_root)

    def list_memories(self):
        """Return this user's MemoryRecord values from disk."""
        return load_memories(self.user_id, self.data_root)
