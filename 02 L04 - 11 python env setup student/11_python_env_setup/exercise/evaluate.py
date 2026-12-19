"""Run: python evaluate.py starter   (or: python evaluate.py solution)"""
import importlib.util
import os
import sys
import unittest

which = sys.argv[1] if len(sys.argv) > 1 else "starter"
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("exercise", os.path.join(here, which, "exercise.py"))
ex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex)
FAKE = "test-only-fake-key-1234567890abcdef"   # obviously not a real key


class Tests(unittest.TestCase):
    def test_parse_basic(self):
        self.assertEqual(ex.parse_env_line("ANTHROPIC_API_KEY=abc"), ("ANTHROPIC_API_KEY", "abc"))

    def test_parse_export_and_quotes(self):
        self.assertEqual(ex.parse_env_line('export ANTHROPIC_API_KEY="abc"'), ("ANTHROPIC_API_KEY", "abc"))

    def test_parse_skips_comments(self):
        self.assertIsNone(ex.parse_env_line("# a comment"))
        self.assertIsNone(ex.parse_env_line("   "))

    def test_status(self):
        self.assertEqual(ex.key_status(None), "missing")
        self.assertEqual(ex.key_status(""), "missing")
        self.assertEqual(ex.key_status("sk-ant-XXXX"), "placeholder")
        self.assertEqual(ex.key_status(FAKE + " "), "whitespace")
        self.assertEqual(ex.key_status(FAKE), "ok")

    def test_report_format(self):
        self.assertEqual(ex.safe_report("ANTHROPIC_API_KEY", FAKE), "ANTHROPIC_API_KEY: ok")

    def test_report_never_leaks(self):
        for v in (FAKE, FAKE + " ", "sk-ant-XXXX"):
            r = ex.safe_report("ANTHROPIC_API_KEY", v)
            for i in range(0, len(v) - 5):
                self.assertNotIn(v[i:i + 6].strip() or "zzzzzz", r.replace("ANTHROPIC_API_KEY", ""))

    def test_gitignore_yes(self):
        self.assertTrue(ex.gitignore_covers_env(".venv/\n.env\n"))

    def test_gitignore_no(self):
        self.assertFalse(ex.gitignore_covers_env(".venv/\n.envrc\n"))


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=1)
