"""Run: python evaluate.py starter   (or: python evaluate.py solution)"""
import copy
import importlib.util
import os
import sys
import unittest

which = sys.argv[1] if len(sys.argv) > 1 else "starter"
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("exercise", os.path.join(here, which, "exercise.py"))
ex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex)


def tool(i, name, inp):
    return {"type": "tool_use", "id": f"t{i}", "name": name, "input": inp}


class FakeModel:
    def __init__(self, responses):
        self.responses, self.seen = list(responses), []

    def __call__(self, messages):
        self.seen.append(copy.deepcopy(messages))
        return self.responses.pop(0)


TWO_TOOLS = {"stop_reason": "tool_use", "content": [{"type": "thinking", "thinking": "", "signature": "s"},
                                                    tool("1", "add", {"a": 1, "b": 2}), tool("2", "add", {"a": 3, "b": 4})]}
DONE = {"stop_reason": "end_turn", "content": [{"type": "text", "text": "3 and 7"}]}


def add(name, inp):
    if name != "add":
        raise ValueError("unknown tool")
    return inp["a"] + inp["b"]


class Tests(unittest.TestCase):
    def test_plain_answer(self):
        self.assertEqual(ex.agent_loop(FakeModel([DONE]), add, "q"), "3 and 7")

    def test_runs_all_tools_one_turn(self):
        m = FakeModel([TWO_TOOLS, DONE])
        self.assertEqual(ex.agent_loop(m, add, "q"), "3 and 7")
        last = m.seen[1]
        self.assertEqual([x["role"] for x in last], ["user", "assistant", "user"])
        self.assertEqual([(r["tool_use_id"], r["content"]) for r in last[2]["content"]], [("t1", "3"), ("t2", "7")])

    def test_assistant_turn_unchanged(self):
        m = FakeModel([TWO_TOOLS, DONE])
        ex.agent_loop(m, add, "q")
        self.assertEqual(m.seen[1][1]["content"], TWO_TOOLS["content"])

    def test_tool_error_becomes_is_error(self):
        bad = {"stop_reason": "tool_use", "content": [tool("9", "nope", {})]}
        m = FakeModel([bad, DONE])
        ex.agent_loop(m, add, "q")
        r = m.seen[1][2]["content"][0]
        self.assertTrue(r["is_error"])
        self.assertEqual(r["tool_use_id"], "t9")

    def test_cap(self):
        m = FakeModel([TWO_TOOLS] * 10)
        out = ex.agent_loop(m, add, "q", max_steps=3)
        self.assertTrue(out.startswith("Stopped after"))
        self.assertEqual(len(m.seen), 3)

    def test_other_stop_reason(self):
        out = ex.agent_loop(FakeModel([{"stop_reason": "max_tokens", "content": []}]), add, "q")
        self.assertTrue(out.startswith("Stopped early"))

    def test_first_message_is_question(self):
        m = FakeModel([DONE])
        ex.agent_loop(m, add, "What is 1+2?")
        self.assertEqual(m.seen[0], [{"role": "user", "content": "What is 1+2?"}])


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=1)
