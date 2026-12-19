"""U28 coding exercise: expiry, deletion, and secret filtering.

Offline. No API key. Finish is_expired, delete_memory, and the
secret filter. Helpers below are already complete. The only token
used here is the synthetic dummy sk-ant-dummy-not-real. Never paste
a real credential.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


DUMMY_SECRET = "sk-ant-dummy-not-real"
SECRET_RE = re.compile(r"sk-ant-[A-Za-z0-9_-]+")


class PathRejected(ValueError):
    """Raised when a memory path is not allowed under the per-user root."""


class DataRootRejected(ValueError):
    """Raised when data_root is a per-user folder, not the application data root."""


class SecretRejected(ValueError):
    """Raised when a memory write would store a secret."""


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


def parse_utc(value):
    text = str(value).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    dt = datetime.fromisoformat(text)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def validate_user_id(user_id):
    if not isinstance(user_id, str) or not user_id or user_id.strip() != user_id:
        raise PathRejected("invalid user id")
    if user_id in (".", ".."):
        raise PathRejected("invalid user id")
    if "/" in user_id or "\\" in user_id or ".." in user_id:
        raise PathRejected("invalid user id")
    return user_id


def user_memories_root(user_id, data_root):
    user_id = validate_user_id(user_id)
    return Path(data_root) / "users" / user_id / "memories"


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


def write_unfiltered(user_id, requested, record, data_root):
    if not isinstance(record, MemoryRecord):
        raise TypeError("record must be a MemoryRecord")
    path = resolve_memory_path(user_id, requested, data_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record_to_dict(record), indent=2) + "\n", encoding="utf-8")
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

def is_expired(record, now=None):
    """EXERCISE (1): return True if expires_at is in the past.

    None or a date in the future is not expired. An unparseable
    timestamp should be treated as not expired. Compare against now
    (default: current UTC time). A timestamp equal to now is expired.
    """
    # TODO: parse record.expires_at and compare it to now.
    raise NotImplementedError("is_expired")


def contains_secret(text):
    """EXERCISE (3): return True if text contains a secret.

    Detect DUMMY_SECRET and any sk-ant- token (SECRET_RE is already
    compiled). Empty or missing text is not a secret.
    """
    # TODO: inspect text for DUMMY_SECRET or SECRET_RE.
    raise NotImplementedError("contains_secret")


def assert_safe_to_write(text):
    """EXERCISE (3): raise SecretRejected if text contains a secret."""
    # TODO: call contains_secret, and raise SecretRejected.
    raise NotImplementedError("assert_safe_to_write")


def write_memory(user_id, requested, record, data_root):
    """EXERCISE (3): run the secret filter, then write."""
    if not isinstance(record, MemoryRecord):
        raise TypeError("record must be a MemoryRecord")
    # TODO: call assert_safe_to_write(record.text) before writing.
    return write_unfiltered(user_id, requested, record, data_root)


def delete_memory(user_id, requested, data_root):
    """EXERCISE (2): delete one memory file under the per-user root.

    Resolve the path first. Return True if a file was removed, False
    if it was already missing.
    """
    # TODO: resolve, then unlink if the file exists.
    raise NotImplementedError("delete_memory")


class MemoryStore:
    """A memory store bound to one user under the application data root."""

    def __init__(self, user_id, data_root):
        self.user_id = validate_user_id(user_id)
        self.data_root = Path(data_root)
        self.memories_root = user_memories_root(self.user_id, self.data_root)

    @classmethod
    def load(cls, user_id, data_root):
        return cls(user_id, data_root)

    def write(self, requested, record):
        return write_memory(self.user_id, requested, record, self.data_root)

    def list_memories(self, now=None):
        """EXERCISE (1 continued): return this user's unexpired records."""
        # TODO: return only records that are not expired.
        return load_memories(self.user_id, self.data_root)

    def delete(self, requested):
        """EXERCISE (2 continued): delete one memory file."""
        return delete_memory(self.user_id, requested, self.data_root)
