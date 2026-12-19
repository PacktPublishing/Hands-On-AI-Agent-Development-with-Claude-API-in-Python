import json
import unittest
from pathlib import Path

from exercise import QUESTION, TRACE, make_fake_client, run_agent


class Evaluate(unittest.TestCase):
    def setUp(self):
        if TRACE.exists():
            TRACE.unlink()
        if TRACE.parent.exists() and not any(TRACE.parent.iterdir()):
            try:
                TRACE.parent.rmdir()
            except OSError:
                pass

    def test_full_run_still_answers(self):
        ans = run_agent(make_fake_client(), QUESTION)
        self.assertIn("A-1057", ans)
        self.assertIn("A-1042", ans)

    def test_partial_answer_includes_order_facts(self):
        ans = run_agent(make_fake_client(), QUESTION, max_iterations=2)
        self.assertIn("gooseneck electric kettle A-1057: delivered 18 days ago", ans)
        self.assertIn("countertop blender A-1042: delivered 40 days ago", ans)

    def test_full_run_writes_three_trace_lines(self):
        run_agent(make_fake_client(), QUESTION)
        self.assertTrue(TRACE.exists(), "Write one JSONL line per iteration to traces/loop.jsonl")
        lines = [ln for ln in TRACE.read_text().splitlines() if ln.strip()]
        self.assertEqual(len(lines), 3, f"expected 3 trace lines, got {len(lines)}")
        parsed = [json.loads(ln) for ln in lines]
        for i, obj in enumerate(parsed, 1):
            for key in ("iteration", "stop_reason", "tool_use_ids", "input_tokens", "output_tokens"):
                self.assertIn(key, obj, f"line {i} missing {key}")
            self.assertEqual(obj["iteration"], i)
        self.assertEqual([o["stop_reason"] for o in parsed], ["tool_use", "tool_use", "end_turn"])
        self.assertEqual(len(parsed[0]["tool_use_ids"]), 1)
        self.assertEqual(len(parsed[1]["tool_use_ids"]), 4)
        self.assertEqual(len(parsed[2]["tool_use_ids"]), 0)
        self.assertNotRegex(TRACE.read_text(), r"sk-ant|ANTHROPIC_API_KEY|api[_-]?key",
                            "No API key belongs in the trace file.")

    def test_capped_run_writes_two_trace_lines(self):
        run_agent(make_fake_client(), QUESTION, max_iterations=2)
        self.assertTrue(TRACE.exists(), "Write the trace even when you hit the cap.")
        lines = [ln for ln in TRACE.read_text().splitlines() if ln.strip()]
        self.assertEqual(len(lines), 2)
        self.assertEqual(json.loads(lines[-1])["stop_reason"], "tool_use")


if __name__ == "__main__":
    unittest.main()
