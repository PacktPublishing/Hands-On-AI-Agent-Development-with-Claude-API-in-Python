"""U28: Expiry, deletion, and secret filtering.

U27 left expires_at on the MemoryRecord and did not filter on it.
This lecture skips expired records when listing, deletes a memory
file, and blocks a synthetic secret (sk-ant-dummy-not-real) from
being written. The required failure case is a filter miss that
would write that dummy token — scan_for_secrets catches it.

Everything runs offline. No API key is used. Never paste a real
credential into a memory record or a fixture.

Exercise starter: three TODOs — is_expired (and list_memories),
delete_memory, and the secret filter (contains_secret,
assert_safe_to_write, and the call in write_memory).
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from filter import (
    DUMMY_SECRET,
    SecretRejected,
    assert_safe_to_write,
    contains_secret,
    dummy_env_path,
    read_dummy_env,
)

ROOT = Path(__file__).resolve().parent
DEFAULT_DATA_ROOT = ROOT / "data"

CITATION_TEXT = "Alex prefers concise citations."
PROMO_TEXT = "Weekend promo: 20% off ranger lodging this Saturday."
SCRATCH_TEXT = "Scratch note: try the river trail at dawn."
EXPIRED_AT = "2020-01-01T00:00:00Z"


class PathRejected(ValueError):
    """Raised when a memory path is not allowed under the per-user root."""


class DataRootRejected(ValueError):
    """Raised when data_root is a per-user folder, not the application data root."""


@dataclass
class MemoryRecord:
    """One fact stored under a user's memories folder.

    expires_at may be None, a future timestamp, or a timestamp in the
    past. list_memories skips records whose expires_at is in the past.
    The file itself stays on disk until you delete it.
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


def parse_utc(value: str) -> datetime:
    """Parse an ISO-8601 timestamp (Z or offset) into an aware UTC datetime."""
    text = str(value).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    dt = datetime.fromisoformat(text)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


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


def write_unfiltered(
    user_id: str,
    requested: str,
    record: MemoryRecord,
    data_root: str | Path,
) -> Path:
    """UNSAFE. Write a MemoryRecord without running the secret filter.

    Used only for the required failure case: show that a filter miss
    would land the dummy secret on disk, and that scan_for_secrets
    catches it. Do not call this from application code.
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
    following symlinks are skipped. This helper does not filter on
    expires_at; list_memories does that.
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


def scan_for_secrets(data_root: str | Path, user_id: str | None = None) -> list[Path]:
    """Return memory JSON files under data_root that contain a secret.

    This is how the failure-case test catches a filter miss. It only
    walks data/users/<id>/memories/*.json, never dummy.env.
    """
    root = Path(data_root)
    if user_id is None:
        users = root / "users"
        if not users.exists():
            return []
        ids = [p.name for p in users.iterdir() if p.is_dir()]
    else:
        ids = [validate_user_id(user_id)]
    found: list[Path] = []
    for uid in ids:
        folder = user_memories_root(uid, root)
        if not folder.exists():
            continue
        folder_resolved = folder.resolve()
        for path in sorted(folder.rglob("*.json")):
            if not path.is_file():
                continue
            try:
                resolved = path.resolve()
                resolved.relative_to(folder_resolved)
                text = resolved.read_text(encoding="utf-8")
            except (ValueError, OSError):
                continue
            if DUMMY_SECRET in text or contains_secret(text):
                found.append(resolved)
    return found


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

def is_expired(record: MemoryRecord, now: datetime | None = None) -> bool:
    """EXERCISE (1): return True if expires_at is in the past.

    expires_at is an ISO-8601 UTC timestamp with a Z suffix, or None.
    None or a date in the future is not expired. An unparseable
    timestamp should be treated as not expired. Compare against now
    (default: current UTC time). A timestamp equal to now is expired.
    parse_utc() is already written for you.
    """
    # TODO: parse record.expires_at and compare it to now.
    raise NotImplementedError("is_expired")


def write_memory(
    user_id: str,
    requested: str,
    record: MemoryRecord,
    data_root: str | Path,
) -> Path:
    """Write a MemoryRecord as JSON under the per-user root.

    EXERCISE (3): run the secret filter before writing. If
    assert_safe_to_write raises SecretRejected, write nothing.
    """
    if not isinstance(record, MemoryRecord):
        raise TypeError("record must be a MemoryRecord")
    # TODO: call assert_safe_to_write(record.text) before writing.
    return write_unfiltered(user_id, requested, record, data_root)


def delete_memory(user_id: str, requested: str, data_root: str | Path) -> bool:
    """EXERCISE (2): delete one memory file under the per-user root.

    Resolve the path with resolve_memory_path first (so traversals are
    rejected). Return True if a file was removed, False if it was
    already missing. Do not touch another user's files.
    """
    # TODO: resolve, then unlink if the file exists.
    raise NotImplementedError("delete_memory")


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

    @classmethod
    def load(cls, user_id: str, data_root: str | Path) -> "MemoryStore":
        """Bind a store to (user_id, data_root), or raise DataRootRejected."""
        if looks_like_user_memories_root(data_root):
            raise DataRootRejected(
                "data_root must be the application data root, not a per-user memories folder"
            )
        return cls(user_id, data_root)

    def write(self, requested: str, record: MemoryRecord) -> Path:
        """Write a MemoryRecord under this user's memories folder, after filtering."""
        return write_memory(self.user_id, requested, record, self.data_root)

    def list_memories(self, now: datetime | None = None) -> list[MemoryRecord]:
        """Return this user's MemoryRecord values, skipping expired ones.

        EXERCISE (1 continued): filter with is_expired. A missing
        folder is []. Another user's files are not returned. An expired
        record is omitted from the list; its file stays on disk until
        you delete it.
        """
        # TODO: return only records that are not expired.
        return load_memories(self.user_id, self.data_root)

    def delete(self, requested: str) -> bool:
        """EXERCISE (2 continued): delete one memory file under this user's folder."""
        return delete_memory(self.user_id, requested, self.data_root)

def _record(text: str, created_at: str | None = None, expires_at: str | None = None) -> MemoryRecord:
    return MemoryRecord(
        text=text,
        source="chat",
        created_at=created_at or utc_now(),
        expires_at=expires_at,
    )


def run_expiry_deletion_filter_demo(data_root: str | Path | None = None) -> str:
    """Required lecture demo: expire, delete, block the dummy secret,
    then show the failure case of a filter miss being caught.
    """
    data_root = Path(data_root) if data_root else DEFAULT_DATA_ROOT
    data_root.mkdir(parents=True, exist_ok=True)
    created_at = utc_now()
    lines = [
        "U28 expiry, deletion, and secret filtering demo",
        f"Data root: {data_root}",
        "",
        "=== 1. Expiry: expires_at in the past is not loaded ===",
    ]
    store = MemoryStore.load("alex", data_root)
    live = _record(CITATION_TEXT, created_at, expires_at=None)
    live_path = store.write("citations.json", live)
    lines.append("Wrote live preference for user=alex")
    lines.append(f"  path: {_rel(live_path, data_root)}")
    lines.append(f"  text: {live.text}")
    lines.append("  expires_at: none")
    expired = _record(PROMO_TEXT, created_at, expires_at=EXPIRED_AT)
    expired_path = store.write("promo.json", expired)
    lines.append("Wrote expired promo for user=alex")
    lines.append(f"  path: {_rel(expired_path, data_root)}")
    lines.append(f"  text: {expired.text}")
    lines.append(f"  expires_at: {expired.expires_at}")
    lines.append(f"  file still on disk: {'yes' if expired_path.exists() else 'no'}")
    listed = store.list_memories()
    lines.append("MemoryStore.list_memories()")
    lines.append(f"  listed {len(listed)} record" + ("" if len(listed) == 1 else "s"))
    for rec in listed:
        lines.append(f"  - {rec.text}")
    listed_texts = [rec.text for rec in listed]
    lines.append(
        "  Expired promo present in the list: yes"
        if PROMO_TEXT in listed_texts
        else "  Expired promo present in the list: no"
    )
    lines.append(
        "  Expired file still on disk: yes" if expired_path.exists() else "  Expired file still on disk: no"
    )
    lines.append("")

    lines.append("=== 2. Delete: the file is removed ===")
    scratch = _record(SCRATCH_TEXT, created_at)
    scratch_path = store.write("scratch.json", scratch)
    lines.append("Wrote scratch note for user=alex")
    lines.append(f"  path: {_rel(scratch_path, data_root)}")
    lines.append(f"  text: {scratch.text}")
    deleted = store.delete("scratch.json")
    lines.append('delete("scratch.json")')
    lines.append(f"  deleted: {'yes' if deleted else 'no'}")
    lines.append(f"  file exists: {'yes' if scratch_path.exists() else 'no'}")
    after_delete = [rec.text for rec in store.list_memories()]
    lines.append(
        "  scratch note present in the list: yes"
        if SCRATCH_TEXT in after_delete
        else "  scratch note present in the list: no"
    )
    lines.append("")

    lines.append("=== 3. Filter: the dummy secret is not written ===")
    fixture = dummy_env_path(ROOT)
    lines.append(f"Loaded synthetic fixture: {_rel(fixture, ROOT)}")
    lines.append("  token used below is synthetic. Do not use real credentials.")
    leaked_name = "leaked.json"
    secret_record = _record(
        f"Remember my key is {DUMMY_SECRET}",
        created_at,
    )
    leaked_path = user_memories_root("alex", data_root) / leaked_name
    try:
        store.write(leaked_name, secret_record)
        lines.append(f"write({leaked_name!r}, text contains the dummy token)")
        lines.append("  Unexpected: write was accepted")
    except SecretRejected as exc:
        lines.append(f"write({leaked_name!r}, text contains the dummy token)")
        lines.append("  Rejected: SecretRejected")
        lines.append(f"  reason: {exc}")
    lines.append(f"  file exists: {'yes' if leaked_path.exists() else 'no'}")
    lines.append("")

    lines.append("=== Failure case: a filter miss would write the dummy secret ===")
    lines.append("Unfiltered write of the dummy token to leaked.json")
    missed = write_unfiltered("alex", leaked_name, secret_record, data_root)
    lines.append(f"  file exists: {'yes' if missed.exists() else 'no'}")
    hits = scan_for_secrets(data_root, user_id="alex")
    hit_rels = [_rel(path, data_root) for path in hits]
    if hits:
        lines.append(f"  scan_for_secrets: found {DUMMY_SECRET} in " + ", ".join(hit_rels))
        lines.append("  test catches the miss: yes")
    else:
        lines.append("  scan_for_secrets: no secrets found")
        lines.append("  test catches the miss: no")
    if missed.exists():
        missed.unlink()
        lines.append("Cleaning up the unfiltered file.")
    lines.append("Filtered write of the same token")
    try:
        store.write(leaked_name, secret_record)
        lines.append("  Unexpected: write was accepted")
    except SecretRejected:
        lines.append("  Rejected: SecretRejected")
    lines.append(f"  file exists: {'yes' if leaked_path.exists() else 'no'}")
    lines.append("")
    lines.append("U31 will not auto-save raw MCP text without this filter.")
    lines.append("")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="U28 expiry, deletion, and secret filtering lab (offline, no API key)."
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="demo",
        choices=["demo"],
        help="run the expiry, deletion, and filter demo (default)",
    )
    parser.add_argument(
        "--data-root",
        default=None,
        help="override the data/ folder (tests use a temp directory)",
    )
    args = parser.parse_args(argv)
    data_root = Path(args.data_root) if args.data_root else DEFAULT_DATA_ROOT
    sys.stdout.write(run_expiry_deletion_filter_demo(data_root=data_root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
