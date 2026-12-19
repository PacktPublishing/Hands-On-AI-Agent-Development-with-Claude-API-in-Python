"""Test harness for U26: Writing memory under a per-user root.

Lecture checks pass out of the box (MemoryRecord, the per-user root,
PathRejected, user id validation). Exercise checks fail until you
finish the three TODOs in u26_memory.py: resolve_memory_path(),
write_memory(), and load_memories().

Run from this folder (no network, no API key):

    pytest test_paths.py -v
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import u26_memory as u26

ROOT = Path(__file__).resolve().parent


def record(text="Alex prefers concise citations.", source="chat", created_at="2026-11-18T12:00:00Z", expires_at=None):
    return u26.MemoryRecord(
        text=text,
        source=source,
        created_at=created_at,
        expires_at=expires_at,
    )


class TestLecture:
    """What the lecture provides. These pass in the starter too."""

    def test_memory_record_has_the_four_fields(self):
        rec = record()
        data = u26.record_to_dict(rec)
        assert data == {
            "text": "Alex prefers concise citations.",
            "source": "chat",
            "created_at": "2026-11-18T12:00:00Z",
            "expires_at": None,
        }
        assert rec.text == data["text"]
        assert rec.source == data["source"]
        assert rec.created_at == data["created_at"]
        assert rec.expires_at is None

    def test_user_memories_root_is_under_data_users_id_memories(self, tmp_path):
        path = u26.user_memories_root("alex", tmp_path)
        assert path == tmp_path / "users" / "alex" / "memories"
        # The helper does not create the folder.
        assert not path.exists()

    def test_path_rejected_is_a_value_error(self):
        assert issubclass(u26.PathRejected, ValueError)
        err = u26.PathRejected("path traversal")
        assert "traversal" in str(err)

    def test_user_id_with_dotdot_is_rejected(self, tmp_path):
        try:
            u26.user_memories_root("../blair", tmp_path)
        except u26.PathRejected:
            return
        raise AssertionError("expected PathRejected for user id ../blair")

    def test_user_id_with_a_slash_is_rejected(self, tmp_path):
        try:
            u26.user_memories_root("alex/../blair", tmp_path)
        except u26.PathRejected:
            return
        raise AssertionError("expected PathRejected for a user id with a slash")

    def test_record_round_trip_keeps_expires_at(self):
        rec = record(expires_at="2026-12-01T00:00:00Z")
        again = u26.record_from_dict(u26.record_to_dict(rec))
        assert again == rec
        assert again.expires_at == "2026-12-01T00:00:00Z"


class TestExercise:
    """The three TODOs. These fail in the starter and pass in the solution."""

    def test_resolve_accepts_a_relative_path_under_the_user_root(self, tmp_path):
        resolved = u26.resolve_memory_path("alex", "citations.json", tmp_path)
        root = (tmp_path / "users" / "alex" / "memories").resolve()
        assert resolved == root / "citations.json"
        assert str(resolved).startswith(str(root))

    def test_resolve_rejects_dotdot_traversal_to_another_user(self, tmp_path):
        try:
            u26.resolve_memory_path("alex", "../blair/memories/secret.md", tmp_path)
        except u26.PathRejected as exc:
            assert "absolute" not in str(exc).lower()
            return
        raise AssertionError("expected PathRejected for ../blair/memories/secret.md")

    def test_resolve_rejects_dotdot_even_when_it_would_stay_inside(self, tmp_path):
        try:
            u26.resolve_memory_path("alex", "sub/../citations.json", tmp_path)
        except u26.PathRejected:
            return
        raise AssertionError("expected PathRejected for a path containing ..")

    def test_resolve_rejects_an_absolute_path(self, tmp_path):
        outside = tmp_path / "outside.txt"
        try:
            u26.resolve_memory_path("alex", str(outside), tmp_path)
        except u26.PathRejected as exc:
            message = str(exc).lower()
            assert "traversal" not in message
            return
        raise AssertionError("expected PathRejected for an absolute path")

    def test_resolve_rejects_a_symlink_escape_outside_the_root(self, tmp_path):
        outside = tmp_path / "outside.txt"
        outside.write_text("secret\n", encoding="utf-8")
        memories = tmp_path / "users" / "alex" / "memories"
        memories.mkdir(parents=True)
        link = memories / "escape.json"
        link.symlink_to(outside)
        try:
            u26.resolve_memory_path("alex", "escape.json", tmp_path)
        except u26.PathRejected:
            assert outside.read_text(encoding="utf-8") == "secret\n"
            return
        raise AssertionError("expected PathRejected for a symlink that leaves the user root")

    def test_resolve_rejects_a_symlink_to_another_user(self, tmp_path):
        blair = tmp_path / "users" / "blair" / "memories"
        blair.mkdir(parents=True)
        secret = blair / "secret.md"
        secret.write_text("blair only\n", encoding="utf-8")
        alex = tmp_path / "users" / "alex" / "memories"
        alex.mkdir(parents=True)
        link = alex / "notes.json"
        link.symlink_to(secret)
        try:
            u26.resolve_memory_path("alex", "notes.json", tmp_path)
        except u26.PathRejected:
            assert secret.read_text(encoding="utf-8") == "blair only\n"
            return
        raise AssertionError("expected PathRejected for a symlink into another user's folder")

    def test_write_memory_lands_only_under_the_user_root(self, tmp_path):
        rec = record()
        path = u26.write_memory("alex", "citations.json", rec, tmp_path)
        root = (tmp_path / "users" / "alex" / "memories").resolve()
        assert path.resolve().is_relative_to(root)
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["text"] == "Alex prefers concise citations."
        assert data["source"] == "chat"
        assert data["created_at"] == "2026-11-18T12:00:00Z"
        assert data["expires_at"] is None
        assert set(data) == {"text", "source", "created_at", "expires_at"}

    def test_write_of_traversal_does_not_create_another_users_file(self, tmp_path):
        rec = record(text="should not land on blair")
        try:
            u26.write_memory("alex", "../blair/memories/secret.md", rec, tmp_path)
        except u26.PathRejected:
            pass
        else:
            raise AssertionError("expected PathRejected for a traversal write")
        blair = tmp_path / "users" / "blair" / "memories" / "secret.md"
        assert not blair.exists()

    def test_write_of_an_absolute_path_does_not_touch_the_file(self, tmp_path):
        outside = tmp_path / "outside.txt"
        outside.write_text("untouched\n", encoding="utf-8")
        rec = record(text="should not overwrite")
        try:
            u26.write_memory("alex", str(outside), rec, tmp_path)
        except u26.PathRejected:
            pass
        else:
            raise AssertionError("expected PathRejected for an absolute write")
        assert outside.read_text(encoding="utf-8") == "untouched\n"

    def test_load_memories_returns_the_record_after_a_fresh_call(self, tmp_path):
        # A "restart": write, then load in a new call with no in-memory list.
        u26.write_memory(
            "alex",
            "format.json",
            record(text="Please always format travel answers as a bullet list."),
            tmp_path,
        )
        loaded = u26.load_memories("alex", tmp_path)
        assert len(loaded) == 1
        assert loaded[0].text == "Please always format travel answers as a bullet list."
        assert loaded[0].source == "chat"
        prefs = u26.prefs_from_memories(loaded)
        assert prefs["format"] == "bullet list"
        reply = u26.mock_reply(
            [{"role": "user", "content": "How should you format travel answers?"}],
            records=loaded,
        )
        assert reply == "Format travel answers as a bullet list."

    def test_load_memories_does_not_return_another_users_files(self, tmp_path):
        u26.write_memory("alex", "citations.json", record(), tmp_path)
        assert u26.load_memories("blair", tmp_path) == []

    def test_demo_cli_writes_refuses_and_remembers_after_restart(self, tmp_path):
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "u26_memory.py"),
                "demo",
                "--data-root",
                str(tmp_path),
            ],
            cwd=str(ROOT),
            check=False,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr
        out = result.stdout
        assert "Alex prefers concise citations." in out
        assert "Wrote" in out and "users/alex/memories/citations.json" in out
        assert "../blair/memories/secret.md" in out
        assert "Rejected:" in out
        assert "File written: no" in out
        assert "/etc/passwd" in out
        assert "symlink escape" in out.lower() or "Rejected:" in out
        assert "Restarting Python, loading alex's scoped store" in out
        assert "Format travel answers as a bullet list." in out
        assert "I don't have a saved preference for that." not in out
        assert "ANTHROPIC_API_KEY" not in out
        assert "sk-ant" not in out
        assert not (tmp_path / "users" / "blair" / "memories" / "secret.md").exists()
        # The citation and format files landed only under alex.
        alex = tmp_path / "users" / "alex" / "memories"
        assert (alex / "citations.json").is_file()
        assert (alex / "format.json").is_file()
