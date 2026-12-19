"""Run: python evaluate.py starter"""
import importlib.util
import os
import sys
import unittest

which = sys.argv[1] if len(sys.argv) > 1 else "starter"
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("exercise", os.path.join(here, which, "exercise.py"))
ex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex)


def boom(city):
    raise ConnectionError("service down")


REG = {"get_weather": lambda city: f"{city}: sunny", "flaky": boom}
CALLS = [{"type": "tool_use", "id": "t1", "name": "get_weather", "input": {"city": "Paris"}},
         {"type": "tool_use", "id": "t2", "name": "get_weather", "input": {"city": "Tokyo"}}]


class Tests(unittest.TestCase):
    def test_one_message_in_order(self):
        msg = ex.build_tool_results(CALLS, REG)
        self.assertEqual(msg["role"], "user")
        self.assertEqual([b["tool_use_id"] for b in msg["content"]], ["t1", "t2"])
        self.assertEqual(msg["content"][1]["content"], "Tokyo: sunny")

    def test_exception_becomes_is_error(self):
        msg = ex.build_tool_results([{"type": "tool_use", "id": "x", "name": "flaky", "input": {"city": "Lima"}}], REG)
        r = msg["content"][0]
        self.assertTrue(r["is_error"])
        self.assertIn("service down", r["content"])

    def test_unknown_tool(self):
        msg = ex.build_tool_results([{"type": "tool_use", "id": "y", "name": "rm_rf", "input": {}}], REG)
        self.assertTrue(msg["content"][0]["is_error"])
        self.assertIn("not allowed", msg["content"][0]["content"])

    def test_valid_history(self):
        h = [{"role": "user", "content": "q"}, {"role": "assistant", "content": CALLS},
             ex.build_tool_results(CALLS, REG)]
        self.assertEqual(ex.history_problems(h), [])

    def test_missing_result(self):
        h = [{"role": "assistant", "content": CALLS},
             {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]}]
        self.assertTrue(any("t2" in p for p in ex.history_problems(h)))

    def test_text_before_results(self):
        h = [{"role": "assistant", "content": CALLS[:1]},
             {"role": "user", "content": [{"type": "text", "text": "here you go"},
                                          {"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]}]
        self.assertTrue(any("text before" in p for p in ex.history_problems(h)))

    def test_plain_text_turns_ok(self):
        self.assertEqual(ex.history_problems([{"role": "user", "content": "hi"},
                                              {"role": "assistant", "content": "hello"}]), [])


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=1)
