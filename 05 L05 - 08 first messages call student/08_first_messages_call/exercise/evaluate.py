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
HAIKU = {"input": 0.10, "output": 0.50}   # $/MTok, 22 Nov 2026 snapshot


class Tests(unittest.TestCase):
    def test_text_only(self):
        self.assertEqual(ex.reply_text([{"type": "text", "text": "Hi"}]), "Hi")

    def test_skips_thinking_first_block(self):
        content = [{"type": "thinking", "thinking": "", "signature": "x"}, {"type": "text", "text": "Answer"}]
        self.assertEqual(ex.reply_text(content), "Answer")

    def test_joins_several_text_blocks(self):
        content = [{"type": "text", "text": "A"}, {"type": "tool_use", "id": "t", "name": "n", "input": {}},
                   {"type": "text", "text": "B"}]
        self.assertEqual(ex.reply_text(content), "AB")

    def test_cost_output_is_5x(self):
        self.assertAlmostEqual(ex.call_cost({"input_tokens": 1_000_000, "output_tokens": 0}, HAIKU), 0.10)
        self.assertAlmostEqual(ex.call_cost({"input_tokens": 0, "output_tokens": 1_000_000}, HAIKU), 0.50)

    def test_cost_small_call(self):
        self.assertAlmostEqual(ex.call_cost({"input_tokens": 20, "output_tokens": 80}, HAIKU), 0.000042)

    def test_monthly(self):
        # 10,000 calls/day, 500 in + 200 out each: $0.00015 per call -> $45 per 30-day month
        self.assertAlmostEqual(ex.monthly_cost(10_000, 500, 200, HAIKU), 45.0)

    def test_cut_off_true(self):
        self.assertTrue(ex.was_cut_off("max_tokens"))

    def test_cut_off_false(self):
        for r in ("end_turn", "tool_use", "stop_sequence", "refusal"):
            self.assertFalse(ex.was_cut_off(r), r)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=1)
