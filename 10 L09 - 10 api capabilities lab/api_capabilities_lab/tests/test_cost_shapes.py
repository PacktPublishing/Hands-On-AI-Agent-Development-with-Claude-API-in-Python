"""Lab checks. Run from the lab folder:  python3 -m pytest -q

These tests fail with NotImplementedError until you finish the TODOs in
cost_shapes.py. No API key and no network are required.
"""
import os
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cost_shapes as cs  # noqa: E402


def job_usage(name):
    t = cs.JOBS[name]
    return {"input_tokens": t["input"], "output_tokens": t["output"]}


class TestRequestCost(unittest.TestCase):
    def test_output_is_5x_input(self):
        # Output costs 5x input on every model in the table (Haiku: $0.50 vs $0.10).
        for model in cs.PRICES:
            out = cs.request_cost(model, {"input_tokens": 0, "output_tokens": 1_000_000})
            inp = cs.request_cost(model, {"input_tokens": 1_000_000, "output_tokens": 0})
            self.assertAlmostEqual(out, 5 * inp, msg=model)

    def test_plain_cost_from_usage(self):
        self.assertAlmostEqual(
            cs.request_cost("claude-haiku-5-5", {"input_tokens": 2_000, "output_tokens": 400}),
            0.0004,
        )
        self.assertAlmostEqual(
            cs.request_cost("claude-haiku-5-5", {"input_tokens": 1_000_000, "output_tokens": 0}),
            0.10,
        )
        self.assertAlmostEqual(
            cs.request_cost("claude-haiku-5-5", {"input_tokens": 0, "output_tokens": 1_000_000}),
            0.50,
        )

    def test_thinking_tokens_billed_as_output(self):
        self.assertAlmostEqual(
            cs.request_cost(
                "claude-haiku-5-5",
                {"input_tokens": 0, "output_tokens": 0, "thinking_tokens": 1_000_000},
            ),
            0.50,
        )
        # 500 visible + 500 thinking = 1,000 output-priced tokens
        self.assertAlmostEqual(
            cs.request_cost(
                "claude-haiku-5-5",
                {"input_tokens": 0, "output_tokens": 500, "thinking_tokens": 500},
            ),
            0.0005,
        )

    def test_batch_halves_cost(self):
        usage = {"input_tokens": 1_000_000, "output_tokens": 0}
        self.assertAlmostEqual(cs.request_cost("claude-sonnet-5-5", usage), 2.00)
        self.assertAlmostEqual(cs.request_cost("claude-sonnet-5-5", usage, batch=True), 1.00)
        # Discount applies to thinking too
        think = {"input_tokens": 0, "output_tokens": 0, "thinking_tokens": 1_000_000}
        self.assertAlmostEqual(cs.request_cost("claude-haiku-5-5", think, batch=True), 0.25)

    def test_cache_read_is_a_fraction_of_input(self):
        # Haiku cache read is $0.01 / MTok — 0.1x the $0.10 input price
        haiku = {"input_tokens": 0, "output_tokens": 0, "cache_read_input_tokens": 1_000_000}
        self.assertAlmostEqual(cs.request_cost("claude-haiku-5-5", haiku), 0.01)
        # Sonnet 5.5 cache read is $0.10 / MTok
        self.assertAlmostEqual(cs.request_cost("claude-sonnet-5-5", haiku), 0.10)
        # Cache write (5-minute) is 1.25x input: Haiku $0.125 / MTok
        write = {"input_tokens": 0, "output_tokens": 0, "cache_creation_input_tokens": 1_000_000}
        self.assertAlmostEqual(cs.request_cost("claude-haiku-5-5", write), 0.125)

    def test_usage_object_and_combined(self):
        # 1,000 in + 100 out + 400 thinking + 10,000 cache-read, Haiku:
        # (1000*0.10 + 100*0.50 + 400*0.50 + 10000*0.01) / 1e6 = 0.00045
        usage = SimpleNamespace(
            input_tokens=1_000,
            output_tokens=100,
            thinking_tokens=400,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=10_000,
        )
        self.assertAlmostEqual(cs.request_cost("claude-haiku-5-5", usage), 0.00045)
        self.assertAlmostEqual(cs.request_cost("claude-haiku-5-5", usage, batch=True), 0.000225)


class TestJobShapes(unittest.TestCase):
    def test_role_play_is_output_heavy(self):
        u = job_usage("Role-play dialogue scene")
        self.assertGreater(cs.output_share("claude-haiku-5-5", u), 0.85)
        self.assertEqual(cs.job_shape("claude-haiku-5-5", u), "output-heavy")

    def test_classify_is_input_heavy(self):
        u = job_usage("Classify a support ticket")
        self.assertLess(cs.output_share("claude-haiku-5-5", u), 0.10)
        self.assertEqual(cs.job_shape("claude-haiku-5-5", u), "input-heavy")

    def test_role_play_ten_thousand_runs(self):
        u = job_usage("Role-play dialogue scene")
        self.assertAlmostEqual(cs.request_cost("claude-haiku-5-5", u) * 10_000, 17.00)
        self.assertAlmostEqual(cs.request_cost("claude-sonnet-5-5", u) * 10_000, 340.00)


if __name__ == "__main__":
    unittest.main()
