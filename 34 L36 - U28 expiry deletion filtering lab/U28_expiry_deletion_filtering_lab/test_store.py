"""Test harness for U28: Expiry, deletion, and secret filtering.

Lecture checks pass out of the box (MemoryRecord, the dummy.env
fixture, SecretRejected, a normal write, raw load of expired files).
Exercise checks fail until you finish the three TODOs:
is_expired() plus list_memories(), delete_memory(), and the secret
filter in filter.py plus the call in write_memory().

Run from this folder (no network, no API key):

    pytest test_store.py -v
"""
from __future__ import annotations

import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import u28_memory as u28
from filter import DUMMY_SECRET, SecretRejected, dummy_env_path, read_dummy_env

ROOT = Path(__file__).resolve().parent
NOW = datetime(2026, 11, 18, 13, 0, 0, tzinfo=timezone.utc)


def record(
    text="Alex prefers concise citations.",
    source="chat",
    created_at="2026-11-18T12:00:00Z",
    expires_at=None,
):
    return u28.MemoryRecord(
        text=text,
        source=source,
        created_at=created_at,
        expires_at=expires_at,
    )


class TestLecture:
    """What the lecture provides. These pass in the starter too."""

    def test_memory_record_has_the_four_fields(self):
        rec = record(expires_at=u28.EXPIRED_AT)
        data = u28.record_to_dict(rec)
        assert data == {
            "text": "Alex prefers concise citations.",
            "source": "chat",
            "created_at": "2026-11-18T12:00:00Z",
            "expires_at": "2020-01-01T00:00:00Z",
        }

    def test_secret_rejected_is_a_value_error(self):
        assert issubclass(SecretRejected, ValueError)
        err = SecretRejected("memory text contains a secret and will not be written")
        assert "secret" in str(err).lower()

    def test_dummy_env_is_synthetic_and_contains_the_dummy_token(self):
        path = dummy_env_path(ROOT)
        assert path.is_file()
        text = read_dummy_env(ROOT)
        assert "not a real key" in text.lower() or "synthetic" in text.lower()
        assert DUMMY_SECRET in text
        assert DUMMY_SECRET == "sk-ant-dummy-not-real"
        # The fixture must not look like a live key: dummy is the whole token.
        assert "sk-ant-api" not in text
        assert "sk-ant-dummy-not-real" in text

    def test_write_of_a_normal_preference_still_lands_under_the_user_root(self, tmp_path):
        path = u28.write_memory("alex", "citations.json", record(), tmp_path)
        root = (tmp_path / "users" / "alex" / "memories").resolve()
        assert path.resolve().is_relative_to(root)
        assert path.name == "citations.json"
        loaded = u28.load_memories("alex", tmp_path)
        assert len(loaded) == 1
        assert loaded[0].text == "Alex prefers concise citations."

    def test_load_memories_returns_the_raw_files_including_expired(self, tmp_path):
        u28.write_unfiltered(
            "alex",
            "promo.json",
            record(text=u28.PROMO_TEXT, expires_at=u28.EXPIRED_AT),
            tmp_path,
        )
        loaded = u28.load_memories("alex", tmp_path)
        assert len(loaded) == 1
        assert loaded[0].text == u28.PROMO_TEXT
        assert loaded[0].expires_at == u28.EXPIRED_AT

    def test_user_id_with_dotdot_is_rejected(self, tmp_path):
        try:
            u28.user_memories_root("../blair", tmp_path)
        except u28.PathRejected:
            return
        raise AssertionError("expected PathRejected for user id ../blair")


class TestExercise:
    """The three TODOs. These fail in the starter and pass in the solution."""

    def test_is_expired_is_true_when_expires_at_is_in_the_past(self):
        rec = record(expires_at="2020-01-01T00:00:00Z")
        assert u28.is_expired(rec, now=NOW) is True

    def test_is_expired_is_false_when_expires_at_is_none(self):
        rec = record(expires_at=None)
        assert u28.is_expired(rec, now=NOW) is False

    def test_is_expired_is_false_when_expires_at_is_in_the_future(self):
        rec = record(expires_at="2027-01-01T00:00:00Z")
        assert u28.is_expired(rec, now=NOW) is False

    def test_list_memories_omits_expired_records_but_the_file_stays(self, tmp_path):
        store = u28.MemoryStore.load("alex", tmp_path)
        store.write(
            "promo.json",
            record(text=u28.PROMO_TEXT, expires_at=u28.EXPIRED_AT),
        )
        store.write("citations.json", record())
        listed = store.list_memories(now=NOW)
        texts = [rec.text for rec in listed]
        assert u28.PROMO_TEXT not in texts
        assert "Alex prefers concise citations." in texts
        assert (tmp_path / "users" / "alex" / "memories" / "promo.json").is_file()

    def test_list_memories_keeps_unexpired_records(self, tmp_path):
        store = u28.MemoryStore.load("alex", tmp_path)
        store.write("citations.json", record())
        store.write(
            "future.json",
            record(text="Trail report is good through Friday.", expires_at="2027-01-01T00:00:00Z"),
        )
        store.write(
            "promo.json",
            record(text=u28.PROMO_TEXT, expires_at=u28.EXPIRED_AT),
        )
        listed = store.list_memories(now=NOW)
        texts = [rec.text for rec in listed]
        assert texts == [
            "Alex prefers concise citations.",
            "Trail report is good through Friday.",
        ]

    def test_delete_removes_the_file(self, tmp_path):
        store = u28.MemoryStore.load("alex", tmp_path)
        path = store.write("scratch.json", record(text=u28.SCRATCH_TEXT))
        assert path.is_file()
        assert store.delete("scratch.json") is True
        assert not path.exists()
        assert u28.SCRATCH_TEXT not in [rec.text for rec in store.list_memories(now=NOW)]

    def test_delete_of_a_missing_file_returns_false(self, tmp_path):
        store = u28.MemoryStore.load("alex", tmp_path)
        assert store.delete("missing.json") is False

    def test_delete_does_not_remove_another_users_file(self, tmp_path):
        alex = u28.MemoryStore.load("alex", tmp_path)
        blair = u28.MemoryStore.load("blair", tmp_path)
        alex.write("citations.json", record())
        blair.write("citations.json", record(text="Blair prefers long citations."))
        assert alex.delete("citations.json") is True
        assert not (tmp_path / "users" / "alex" / "memories" / "citations.json").exists()
        assert (tmp_path / "users" / "blair" / "memories" / "citations.json").is_file()
        assert [rec.text for rec in blair.list_memories(now=NOW)] == [
            "Blair prefers long citations."
        ]

    def test_write_rejects_the_dummy_secret_and_writes_nothing(self, tmp_path):
        store = u28.MemoryStore.load("alex", tmp_path)
        try:
            store.write(
                "leaked.json",
                record(text=f"Remember my key is {DUMMY_SECRET}"),
            )
        except SecretRejected:
            path = tmp_path / "users" / "alex" / "memories" / "leaked.json"
            assert not path.exists()
            return
        raise AssertionError("expected SecretRejected when writing the dummy secret")

    def test_write_rejects_the_dummy_env_contents(self, tmp_path):
        store = u28.MemoryStore.load("alex", tmp_path)
        fixture = read_dummy_env(ROOT)
        try:
            store.write("env.json", record(text=fixture))
        except SecretRejected:
            path = tmp_path / "users" / "alex" / "memories" / "env.json"
            assert not path.exists()
            return
        raise AssertionError("expected SecretRejected when writing dummy.env contents")

    def test_scan_for_secrets_catches_an_unfiltered_write(self, tmp_path):
        # Required failure case: a filter miss would write the dummy secret.
        rec = record(text=f"Remember my key is {DUMMY_SECRET}")
        path = u28.write_unfiltered("alex", "leaked.json", rec, tmp_path)
        assert path.is_file()
        hits = u28.scan_for_secrets(tmp_path, user_id="alex")
        assert path.resolve() in [hit.resolve() for hit in hits]
        # The filtered write must still refuse, and must not leave the file
        # if we clean up first and go through MemoryStore.write.
        path.unlink()
        store = u28.MemoryStore.load("alex", tmp_path)
        try:
            store.write("leaked.json", rec)
        except SecretRejected:
            assert not (tmp_path / "users" / "alex" / "memories" / "leaked.json").exists()
            return
        raise AssertionError("expected SecretRejected after the filter miss was caught")

    def test_demo_cli_expires_deletes_and_blocks_the_dummy_secret(self, tmp_path):
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "u28_memory.py"),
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
        assert "Expiry: expires_at in the past is not loaded" in out
        assert "Alex prefers concise citations." in out
        assert "Weekend promo: 20% off ranger lodging this Saturday." in out
        assert "Expired promo present in the list: no" in out
        assert "Expired file still on disk: yes" in out
        assert "Delete: the file is removed" in out
        assert "scratch note present in the list: no" in out
        assert "file exists: no" in out
        assert "Filter: the dummy secret is not written" in out
        assert "Rejected: SecretRejected" in out
        assert "Failure case: a filter miss would write the dummy secret" in out
        assert "test catches the miss: yes" in out
        assert "U31 will not auto-save raw MCP text without this filter." in out
        assert DUMMY_SECRET in out
        # No live-looking key, and the unfiltered leak is cleaned up.
        assert "sk-ant-api" not in out
        leaked = tmp_path / "users" / "alex" / "memories" / "leaked.json"
        assert not leaked.exists()
        assert (tmp_path / "users" / "alex" / "memories" / "citations.json").is_file()
        assert (tmp_path / "users" / "alex" / "memories" / "promo.json").is_file()
        assert not (tmp_path / "users" / "alex" / "memories" / "scratch.json").exists()
