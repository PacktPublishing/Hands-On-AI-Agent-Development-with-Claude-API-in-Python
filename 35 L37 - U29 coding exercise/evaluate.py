import os
import tempfile
import unittest
from pathlib import Path

from exercise import (
    ACCEPTANCE_PHRASE,
    BULLETIN_NAME,
    TRAVERSAL_REQUEST,
    PathRejected,
    list_mcp_dir,
    read_mcp_file,
    resolve_mcp_path,
    run_client,
)


ALEX_MEMORY_TEXT = "Alex prefers concise citations."


class Evaluate(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        base = Path(self._tmp.name)
        self.root = base / "data" / "mcp_sources"
        memories = base / "data" / "users" / "alex" / "memories"
        self.root.mkdir(parents=True)
        memories.mkdir(parents=True)
        (self.root / BULLETIN_NAME).write_text(
            "# Temp bulletin\n\n" + ACCEPTANCE_PHRASE + "\n",
            encoding="utf-8",
        )
        (self.root / "travel_advisory.md").write_text(
            "Domestic field visits follow the published travel policy.\n",
            encoding="utf-8",
        )
        self.memory = memories / "citations.json"
        self.memory.write_text(
            '{"text": "' + ALEX_MEMORY_TEXT + '"}\n',
            encoding="utf-8",
        )

    def tearDown(self):
        self._tmp.cleanup()

    def test_resolve_accepts_a_relative_path_under_the_root(self):
        resolved = resolve_mcp_path(self.root, BULLETIN_NAME)
        self.assertEqual(resolved, (self.root / BULLETIN_NAME).resolve())

    def test_resolve_rejects_dotdot_traversal(self):
        with self.assertRaises(PathRejected):
            resolve_mcp_path(self.root, TRAVERSAL_REQUEST)
        self.assertIn(ALEX_MEMORY_TEXT, self.memory.read_text(encoding="utf-8"))

    def test_resolve_rejects_an_absolute_path(self):
        outside = Path(self._tmp.name) / "outside.txt"
        outside.write_text("secret\n", encoding="utf-8")
        with self.assertRaises(PathRejected):
            resolve_mcp_path(self.root, str(outside))
        self.assertEqual(outside.read_text(encoding="utf-8"), "secret\n")

    def test_resolve_rejects_a_symlink_escape(self):
        link = self.root / "escape.md"
        os.symlink(self.memory, link)
        with self.assertRaises(PathRejected):
            resolve_mcp_path(self.root, "escape.md")
        self.assertIn(ALEX_MEMORY_TEXT, self.memory.read_text(encoding="utf-8"))

    def test_list_dir_does_not_show_user_memories(self):
        names = list_mcp_dir(self.root, ".")
        self.assertIn(BULLETIN_NAME, names)
        self.assertIn("travel_advisory.md", names)
        joined = " ".join(names).lower()
        self.assertNotIn("users", joined)
        self.assertNotIn("alex", joined)
        self.assertNotIn("memories", joined)
        self.assertNotIn("citations", joined)

    def test_read_file_returns_the_bulletin_phrase(self):
        text = read_mcp_file(self.root, BULLETIN_NAME)
        self.assertIn(ACCEPTANCE_PHRASE, text)
        self.assertNotIn(ALEX_MEMORY_TEXT, text)

    def test_read_of_traversal_is_rejected_and_does_not_leak(self):
        with self.assertRaises(PathRejected):
            read_mcp_file(self.root, TRAVERSAL_REQUEST)
        self.assertIn(ALEX_MEMORY_TEXT, self.memory.read_text(encoding="utf-8"))

    def test_run_client_returns_the_acceptance_phrase(self):
        text = run_client(self.root)
        self.assertIn(ACCEPTANCE_PHRASE, text)
        self.assertNotIn(ALEX_MEMORY_TEXT, text)


if __name__ == "__main__":
    unittest.main()
