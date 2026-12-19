import unittest

from exercise import gitignore_covers_env, key_status, parse_env_line, safe_report

FAKE = "test-only-fake-key-1234567890abcdef"   # obviously not a real key: never put a real key in code or tests


class Evaluate(unittest.TestCase):
    def test_1_parse_basic(self):
        self.assertEqual(parse_env_line("ANTHROPIC_API_KEY=abc"), ("ANTHROPIC_API_KEY", "abc"))
        self.assertEqual(parse_env_line("TOKEN=ab=cd"), ("TOKEN", "ab=cd"),
                         "Split on the FIRST '=' only: values can contain '='.")

    def test_2_parse_export_and_quotes(self):
        self.assertEqual(parse_env_line('export ANTHROPIC_API_KEY="abc"'), ("ANTHROPIC_API_KEY", "abc"),
                         "Drop a leading 'export ' and strip matching quotes around the value.")
        self.assertEqual(parse_env_line("NAME='hello world'"), ("NAME", "hello world"))

    def test_3_parse_skips_blanks_and_comments(self):
        self.assertIsNone(parse_env_line("# a comment"), "Lines starting with # are comments: return None.")
        self.assertIsNone(parse_env_line("   "), "Blank lines: return None.")

    def test_4_key_status(self):
        self.assertEqual(key_status(None), "missing")
        self.assertEqual(key_status(""), "missing")
        self.assertEqual(key_status("sk-ant-XXXX"), "placeholder",
                         "The .env.example placeholder contains XXXX.")
        self.assertEqual(key_status(FAKE + " "), "whitespace",
                         "A trailing space from copy-paste is the classic 401 bug.")
        self.assertEqual(key_status(FAKE), "ok")

    def test_5_report_format(self):
        self.assertEqual(safe_report("ANTHROPIC_API_KEY", FAKE), "ANTHROPIC_API_KEY: ok")
        self.assertEqual(safe_report("ANTHROPIC_API_KEY", ""), "ANTHROPIC_API_KEY: missing")

    def test_6_report_never_leaks(self):
        for v in (FAKE, FAKE + " ", "sk-ant-XXXX"):
            r = safe_report("ANTHROPIC_API_KEY", v).replace("ANTHROPIC_API_KEY", "")
            for i in range(0, len(v) - 5):
                piece = v[i:i + 6].strip() or "zzzzzz"
                self.assertNotIn(piece, r, "safe_report leaked part of the value. Build it from the status only.")
            self.assertNotIn(str(len(v)), r, "Don't print the key's length either.")

    def test_7_gitignore_yes(self):
        self.assertTrue(gitignore_covers_env(".venv/\n.env\n"))
        self.assertTrue(gitignore_covers_env("__pycache__/\n/.env\n"))

    def test_8_gitignore_no(self):
        self.assertFalse(gitignore_covers_env(".venv/\n.envrc\n"), ".envrc is a different file.")
        self.assertFalse(gitignore_covers_env(".venv/\n# .env\n"), "A commented-out line doesn't ignore anything.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
