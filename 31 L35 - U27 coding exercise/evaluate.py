import tempfile
import unittest
from pathlib import Path

from exercise import (
    DataRootRejected,
    MemoryRecord,
    MemoryStore,
    looks_like_user_memories_root,
    write_memory,
)


def record(text="Alex prefers concise citations.", source="chat", created_at="2026-11-18T12:00:00Z"):
    return MemoryRecord(
        text=text,
        source=source,
        created_at=created_at,
        expires_at=None,
    )


class Evaluate(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.data_root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_looks_like_user_memories_root_is_true_for_a_memories_folder(self):
        folder = self.data_root / "users" / "alex" / "memories"
        folder.mkdir(parents=True)
        self.assertTrue(looks_like_user_memories_root(folder))

    def test_looks_like_user_memories_root_is_false_for_the_data_root(self):
        (self.data_root / "users" / "alex" / "memories").mkdir(parents=True)
        self.assertFalse(looks_like_user_memories_root(self.data_root))

    def test_load_binds_the_user_under_the_application_data_root(self):
        store = MemoryStore.load("alex", self.data_root)
        self.assertEqual(store.user_id, "alex")
        self.assertEqual(Path(store.data_root).resolve(), self.data_root.resolve())
        self.assertEqual(store.memories_root, self.data_root / "users" / "alex" / "memories")

    def test_load_rejects_alex_root_when_user_is_blair(self):
        write_memory("alex", "citations.json", record(), self.data_root)
        alex_root = self.data_root / "users" / "alex" / "memories"
        with self.assertRaises(DataRootRejected):
            MemoryStore.load("blair", alex_root)

    def test_list_memories_returns_the_record_after_a_fresh_load(self):
        MemoryStore.load("alex", self.data_root).write("citations.json", record())
        reloaded = MemoryStore.load("alex", self.data_root)
        loaded = reloaded.list_memories()
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].text, "Alex prefers concise citations.")
        self.assertEqual(loaded[0].source, "chat")

    def test_list_memories_does_not_return_another_users_files(self):
        MemoryStore.load("alex", self.data_root).write("citations.json", record())
        blair = MemoryStore.load("blair", self.data_root)
        self.assertEqual(blair.list_memories(), [])

    def test_list_memories_returns_empty_for_a_missing_folder(self):
        store = MemoryStore.load("alex", self.data_root)
        self.assertEqual(store.list_memories(), [])

    def test_write_via_the_store_lands_only_under_that_user(self):
        store = MemoryStore.load("alex", self.data_root)
        path = store.write("citations.json", record())
        root = (self.data_root / "users" / "alex" / "memories").resolve()
        self.assertTrue(str(path.resolve()).startswith(str(root)))
        self.assertFalse(
            (self.data_root / "users" / "blair" / "memories" / "citations.json").exists()
        )


if __name__ == "__main__":
    unittest.main()
