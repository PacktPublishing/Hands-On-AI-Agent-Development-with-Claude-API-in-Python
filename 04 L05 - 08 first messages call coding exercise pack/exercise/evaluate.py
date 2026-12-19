import unittest

from exercise import call_cost, monthly_cost, reply_text, was_cut_off

HAIKU = {"input": 0.10, "output": 0.50}   # USD per million tokens (Haiku 5.5, 22 Nov 2026)
THINK = {"type": "thinking", "thinking": "", "signature": "sig"}


def resp(*blocks, stop="end_turn"):
    return {"content": list(blocks), "stop_reason": stop, "usage": {"input_tokens": 0, "output_tokens": 0}}


def text(t):
    return {"type": "text", "text": t}


class Evaluate(unittest.TestCase):
    def test_1_reply_text_plain(self):
        self.assertEqual(reply_text(resp(text("Hello"))), "Hello")

    def test_2_reply_text_skips_thinking_first(self):
        self.assertEqual(reply_text(resp(THINK, text("Answer"))), "Answer",
                         "content[0] can be a thinking block: keep only blocks with type == 'text'.")

    def test_3_reply_text_joins_text_blocks(self):
        tool = {"type": "tool_use", "id": "toolu_1", "name": "lookup", "input": {}}
        self.assertEqual(reply_text(resp(text("A"), tool, text("B"))), "AB",
                         "Join every text block in order and skip other block types.")

    def test_4_output_costs_more_than_input(self):
        one_m_in = call_cost({"input_tokens": 1_000_000, "output_tokens": 0}, HAIKU)
        one_m_out = call_cost({"input_tokens": 0, "output_tokens": 1_000_000}, HAIKU)
        self.assertAlmostEqual(one_m_in, 0.10, msg="1M input tokens on Haiku 5.5 = $0.10 (prices are per MILLION).")
        self.assertAlmostEqual(one_m_out, 0.50, msg="1M output tokens on Haiku 5.5 = $0.50.")
        self.assertGreater(one_m_out, one_m_in, "Output tokens cost more than input tokens.")

    def test_5_cost_small_call(self):
        # 19 in + 74 out: (19 * 0.10 + 74 * 0.50) / 1e6 = $0.0000389
        self.assertAlmostEqual(call_cost({"input_tokens": 19, "output_tokens": 74}, HAIKU), 0.0000389, places=10)
        self.assertAlmostEqual(call_cost({"input_tokens": 2_000_000}, HAIKU), 0.20,
                               msg="A missing usage field counts as 0.")

    def test_6_monthly_cost(self):
        # 10,000 calls/day x 500 in + 200 out = $0.00015 per call -> $45.00 per 30-day month
        self.assertAlmostEqual(monthly_cost(10_000, 500, 200, HAIKU), 45.0)
        self.assertAlmostEqual(monthly_cost(10_000, 500, 200, HAIKU, days=31), 46.5)

    def test_7_cut_off_true(self):
        self.assertTrue(was_cut_off(resp(text("partial an"), stop="max_tokens")))

    def test_8_cut_off_false(self):
        for s in ("end_turn", "tool_use", "stop_sequence", "refusal"):
            self.assertFalse(was_cut_off(resp(text("x"), stop=s)), f"stop_reason {s!r} is not a cut-off")


if __name__ == "__main__":
    unittest.main(verbosity=2)
