import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from exercise import (
    DUMMY_SECRET,
    MemoryRecord,
    MemoryStore,
    SecretRejected,
    is_expired,
    write_unfiltered,
)


NOW = datetime(2026, 11, 18, 13, 0, 0, tzinfo=timezone.utc)


def record(text="Alex prefers concise citations.", source="chat", created_at="2026-11-18T12:00:00Z", expires_at=None):
    return MemoryRecord(
        text=text,
        source=source,
        created_at=created_at,
        expires_at=expires_at,
    )


class Evaluate(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.data_root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_is_expired_is_true_when_expires_at_is_in_the_past(self):
        rec = record(expires_at="2020-01-01T00:00:00Z")
        self.assertTrue(is_expired(rec, now=NOW))

    def test_is_expired_is_false_when_expires_at_is_none(self):
        self.assertFalse(is_expired(record(expires_at=None), now=NOW))

    def test_list_memories_omits_expired_records_but_the_file_stays(self):
        store = MemoryStore.load("alex", self.data_root)
        store.write("promo.json", record(text="Weekend promo: 20% off ranger lodging this Saturday.", expires_at="2020-01-01T00:00:00Z"))
        store.write("citations.json", record())
        listed = store.list_memories(now=NOW)
        texts = [rec.text for rec in listed]
        self.assertNotIn("Weekend promo: 20% off ranger lodging this Saturday.", texts)
        self.assertIn("Alex prefers concise citations.", texts)
        self.assertTrue((self.data_root / "users" / "alex" / "memories" / "promo.json").is_file())

    def test_delete_removes_the_file(self):
        store = MemoryStore.load("alex", self.data_root)
        path = store.write("scratch.json", record(text="Scratch note: try the river trail at dawn."))
        self.assertTrue(path.is_file())
        self.assertTrue(store.delete("scratch.json"))
        self.assertFalse(path.exists())

    def test_delete_of_a_missing_file_returns_false(self):
        store = MemoryStore.load("alex", self.data_root)
        self.assertFalse(store.delete("missing.json"))

    def test_write_rejects_the_dummy_secret_and_writes_nothing(self):
        store = MemoryStore.load("alex", self.data_root)
        with self.assertRaises(SecretRejected):
            store.write("leaked.json", record(text="Remember my key is " + DUMMY_SECRET))
        self.assertFalse((self.data_root / "users" / "alex" / "memories" / "leaked.json").exists())

    def test_write_rejects_the_dummy_token_inside_other_text(self):
        store = MemoryStore.load("alex", self.data_root)
        with self.assertRaises(SecretRejected):
            store.write("env.json", record(text="ANTHROPIC_API_KEY=" + DUMMY_SECRET + "\n"))
        self.assertFalse((self.data_root / "users" / "alex" / "memories" / "env.json").exists())

    def test_write_of_a_normal_preference_still_works(self):
        store = MemoryStore.load("alex", self.data_root)
        path = store.write("citations.json", record())
        root = (self.data_root / "users" / "alex" / "memories").resolve()
        self.assertTrue(str(path.resolve()).startswith(str(root)))
        loaded = store.list_memories(now=NOW)
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].text, "Alex prefers concise citations.")
        self.assertFalse(is_expired(loaded[0], now=NOW))


if __name__ == "__main__":
    unittest.main()
