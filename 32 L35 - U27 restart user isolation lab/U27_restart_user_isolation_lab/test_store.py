"""Test harness for U27: Restart and user isolation.

Lecture checks pass out of the box (MemoryRecord, the per-user root,
DataRootRejected, the U26 write/load helpers). Exercise checks fail
until you finish the three TODOs in u27_memory.py:
looks_like_user_memories_root(), MemoryStore.load(), and
MemoryStore.list_memories().

Run from this folder (no network, no API key):

    pytest test_store.py -v
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import u27_memory as u27

ROOT = Path(__file__).resolve().parent


def record(
    text="Alex prefers concise citations.",
    source="chat",
    created_at="2026-11-18T12:00:00Z",
    expires_at=None,
):
    return u27.MemoryRecord(
        text=text,
        source=source,
        created_at=created_at,
        expires_at=expires_at,
    )


class TestLecture:
    """What the lecture provides. These pass in the starter too."""

    def test_memory_record_has_the_four_fields(self):
        rec = record()
        data = u27.record_to_dict(rec)
        assert data == {
            "text": "Alex prefers concise citations.",
            "source": "chat",
            "created_at": "2026-11-18T12:00:00Z",
            "expires_at": None,
        }

    def test_user_memories_root_is_under_data_users_id_memories(self, tmp_path):
        path = u27.user_memories_root("alex", tmp_path)
        assert path == tmp_path / "users" / "alex" / "memories"
        assert not path.exists()

    def test_data_root_rejected_is_a_value_error(self):
        assert issubclass(u27.DataRootRejected, ValueError)
        err = u27.DataRootRejected(
            "data_root must be the application data root, not a per-user memories folder"
        )
        assert "data_root" in str(err)

    def test_user_id_with_dotdot_is_rejected(self, tmp_path):
        try:
            u27.user_memories_root("../blair", tmp_path)
        except u27.PathRejected:
            return
        raise AssertionError("expected PathRejected for user id ../blair")

    def test_write_memory_lands_only_under_the_user_root(self, tmp_path):
        path = u27.write_memory("alex", "citations.json", record(), tmp_path)
        root = (tmp_path / "users" / "alex" / "memories").resolve()
        assert path.resolve().is_relative_to(root)
        assert path.name == "citations.json"

    def test_load_memories_does_not_return_another_users_files(self, tmp_path):
        u27.write_memory("alex", "citations.json", record(), tmp_path)
        assert u27.load_memories("blair", tmp_path) == []
        loaded = u27.load_memories("alex", tmp_path)
        assert len(loaded) == 1
        assert loaded[0].text == "Alex prefers concise citations."


class TestExercise:
    """The three TODOs. These fail in the starter and pass in the solution."""

    def test_looks_like_user_memories_root_is_true_for_a_memories_folder(self, tmp_path):
        folder = tmp_path / "users" / "alex" / "memories"
        folder.mkdir(parents=True)
        assert u27.looks_like_user_memories_root(folder) is True
        assert u27.looks_like_user_memories_root(folder / "") is True

    def test_looks_like_user_memories_root_is_true_for_a_user_folder(self, tmp_path):
        folder = tmp_path / "users" / "alex"
        folder.mkdir(parents=True)
        assert u27.looks_like_user_memories_root(folder) is True

    def test_looks_like_user_memories_root_is_false_for_the_data_root(self, tmp_path):
        (tmp_path / "users" / "alex" / "memories").mkdir(parents=True)
        assert u27.looks_like_user_memories_root(tmp_path) is False
        assert u27.looks_like_user_memories_root(tmp_path / "users") is False

    def test_load_binds_the_user_under_the_application_data_root(self, tmp_path):
        store = u27.MemoryStore.load("alex", tmp_path)
        assert store.user_id == "alex"
        assert Path(store.data_root).resolve() == tmp_path.resolve()
        assert store.memories_root == tmp_path / "users" / "alex" / "memories"

    def test_load_rejects_alex_memories_folder_as_data_root(self, tmp_path):
        alex_root = tmp_path / "users" / "alex" / "memories"
        alex_root.mkdir(parents=True)
        try:
            u27.MemoryStore.load("alex", alex_root)
        except u27.DataRootRejected:
            return
        raise AssertionError("expected DataRootRejected when data_root is alex's memories folder")

    def test_load_rejects_alex_root_when_user_is_blair(self, tmp_path):
        u27.write_memory("alex", "citations.json", record(), tmp_path)
        alex_root = u27.user_memories_root("alex", tmp_path)
        try:
            u27.MemoryStore.load("blair", alex_root)
        except u27.DataRootRejected as exc:
            message = str(exc).lower()
            assert "alex prefers concise citations." not in message
            return
        raise AssertionError(
            "expected DataRootRejected when passing alex's root with user_id=blair"
        )

    def test_list_memories_returns_the_record_after_a_fresh_load(self, tmp_path):
        writer = u27.MemoryStore.load("alex", tmp_path)
        writer.write("citations.json", record())
        # A "restart": a new MemoryStore, no in-memory list carried over.
        reloaded = u27.MemoryStore.load("alex", tmp_path)
        loaded = reloaded.list_memories()
        assert len(loaded) == 1
        assert loaded[0].text == "Alex prefers concise citations."
        assert loaded[0].source == "chat"

    def test_list_memories_does_not_return_another_users_files(self, tmp_path):
        u27.MemoryStore.load("alex", tmp_path).write("citations.json", record())
        blair = u27.MemoryStore.load("blair", tmp_path)
        assert blair.list_memories() == []

    def test_list_memories_returns_empty_for_a_missing_folder(self, tmp_path):
        store = u27.MemoryStore.load("alex", tmp_path)
        assert store.list_memories() == []

    def test_write_via_the_store_lands_only_under_that_user(self, tmp_path):
        store = u27.MemoryStore.load("alex", tmp_path)
        path = store.write("citations.json", record())
        root = (tmp_path / "users" / "alex" / "memories").resolve()
        assert path.resolve().is_relative_to(root)
        assert not (tmp_path / "users" / "blair" / "memories" / "citations.json").exists()

    def test_preference_survives_a_real_process_restart(self, tmp_path):
        writer = u27.MemoryStore.load("alex", tmp_path)
        writer.write("citations.json", record())
        env = os.environ.copy()
        env[u27.RELOAD_ENV] = "1"
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "u27_memory.py"),
                "demo",
                "--data-root",
                str(tmp_path),
            ],
            cwd=str(ROOT),
            env=env,
            check=False,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr
        out = result.stdout
        assert "Alex prefers concise citations." in out
        assert "listed 1 record" in out
        assert "Blair cannot list Alex's files: yes" in out
        assert "ANTHROPIC_API_KEY" not in out
        assert "sk-ant" not in out

    def test_demo_cli_writes_restarts_isolates_and_refuses_the_wrong_root(self, tmp_path):
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "u27_memory.py"),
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
        assert "Process 1: write Alex's preference" in out
        assert "users/alex/memories/citations.json" in out
        assert "Alex prefers concise citations." in out
        assert "Process 1 is quitting" in out
        assert "Process 2: fresh Python process, same data root" in out
        assert "Alex's preference present: yes" in out
        assert "Blair cannot list Alex's files: yes" in out
        assert "Failure case: pass Alex's root with user_id=blair" in out
        assert "DataRootRejected" in out
        assert "Alex's files listed: no" in out
        assert "I don't have a saved preference for that." not in out
        assert "ANTHROPIC_API_KEY" not in out
        assert "sk-ant" not in out
        alex = tmp_path / "users" / "alex" / "memories"
        assert (alex / "citations.json").is_file()
        assert (alex / "format.json").is_file()
