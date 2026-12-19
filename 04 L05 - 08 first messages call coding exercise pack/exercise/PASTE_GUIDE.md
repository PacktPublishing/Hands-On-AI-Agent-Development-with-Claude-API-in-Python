# PASTE GUIDE: Coding Exercise: Read a Reply and Price It

Course 6004036, Section 1, directly after the new lecture "Your First Messages API Call". The lecture's outro introduces it ("four helpers... reply text, call costs, monthly costs, was cut off... eight test cases"), so the names and count match what Justin says on camera.
Pattern: lecture -> coding exercise (same as CE1-CE7). Curriculum > + Curriculum item > Coding Exercise.
Language: **Python 3** (unittest). Udemy names the learner file `exercise.py` and the test file `evaluate.py`; keep those names (the tests `from exercise import ...`).
Leave it unpublished until the new lecture is live and Justin approves.
Verified on the box: starter 8/8 fail (NotImplementedError), solution 8/8 pass, stdlib only, no key and no network. Mutation checks: swapping input/output prices fails 3 tests; reading content[0] fails 2. Reproduce with `./run_tests.sh starter` / `./run_tests.sh solution`.

Each block below is plain text for one field.

==================================================================
FIELD: Exercise title
==================================================================
Coding Exercise: Read a Reply and Price It

==================================================================
FIELD: Learning objective
==================================================================
Read a Messages API reply safely (text blocks only), price a call knowing output tokens cost more than input, project a monthly cost, and detect a reply cut off by max_tokens.

==================================================================
FIELD: Instructions (Step 1 > Instructions, markdown)
==================================================================
# Coding Exercise: Read a Reply and Price It

**Goes with:** Your First Messages API Call · **Time:** 10 min · **Python 3, standard library only. No API key, no network.**

In the lecture you made a Messages API call, read the reply safely and worked out what it cost.
Now write the four helpers behind that code. You'll reuse them all through the course.

Each `response` here is a plain dict shaped like the JSON the Messages API returns:

```python
{
    "content": [
        {"type": "thinking", "thinking": "", "signature": "..."},   # may or may not be there
        {"type": "text", "text": "An API is a contract..."},
    ],
    "stop_reason": "end_turn",
    "usage": {"input_tokens": 19, "output_tokens": 74},
}
```

Complete the four functions in `exercise.py`:

1. **`reply_text(response)`**: join the `"text"` of every block whose `"type"` is `"text"`, in order,
   and skip every other block. Don't use `content[0]`: Claude 5.x models think adaptively, so the first block can be a thinking block.
2. **`call_cost(usage, prices)`**: dollars for one call. Prices are USD **per million tokens (MTok)**,
   e.g. `{"input": 0.10, "output": 0.50}`. **Output tokens cost more than input tokens** (5x on every current Claude model).
   A missing usage field counts as 0.
3. **`monthly_cost(calls_per_day, avg_input, avg_output, prices, days=30)`**: what a feature costs per month.
4. **`was_cut_off(response)`**: `True` only when `stop_reason` is `"max_tokens"` (the reply ran out of room).

The tests use the Haiku 5.5 list prices from the lecture (22 Nov 2026): $0.10 input / $0.50 output per MTok.
Click **Run tests** when you're done. Pass all 8 tests to finish.

==================================================================
FIELD: Solution file  exercise.py  (Step 2 > Author solution, left pane)
==================================================================
"""Read a reply and price it: reference solution."""


def reply_text(response):
    return "".join(b.get("text", "") for b in response.get("content", []) if b.get("type") == "text")


def call_cost(usage, prices):
    return (usage.get("input_tokens", 0) * prices["input"]
            + usage.get("output_tokens", 0) * prices["output"]) / 1_000_000


def monthly_cost(calls_per_day, avg_input, avg_output, prices, days=30):
    per_call = call_cost({"input_tokens": avg_input, "output_tokens": avg_output}, prices)
    return per_call * calls_per_day * days


def was_cut_off(response):
    return response.get("stop_reason") == "max_tokens"

==================================================================
FIELD: Evaluation file  evaluate.py  (Step 2 > Author solution, right pane)
==================================================================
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

==================================================================
FIELD: Learner starter file  exercise.py  (Step 3 > Learner's file)
==================================================================
"""Read a reply and price it. Fill in every TODO.
Standard library only: the tests need no API key and no network."""


def reply_text(response):
    """Join the text of every {"type": "text"} block in response["content"], in order.
    Skip thinking / tool_use / any other block. Don't rely on content[0]."""
    # TODO
    raise NotImplementedError


def call_cost(usage, prices):
    """Dollars for one call.
    usage  = {"input_tokens": int, "output_tokens": int}   (a missing key counts as 0)
    prices = {"input": $ per million tokens, "output": $ per million tokens}"""
    # TODO
    raise NotImplementedError


def monthly_cost(calls_per_day, avg_input, avg_output, prices, days=30):
    """Dollars per month for calls_per_day calls averaging avg_input / avg_output tokens each."""
    # TODO
    raise NotImplementedError


def was_cut_off(response):
    """True only if the reply stopped because it hit max_tokens."""
    # TODO
    raise NotImplementedError

==================================================================
FIELD: Hints
==================================================================
- reply_text: "".join(...) over a generator that keeps only blocks where b.get("type") == "text".
- call_cost: (input_tokens * input_price + output_tokens * output_price) / 1_000_000. Use usage.get(key, 0).
- monthly_cost: reuse call_cost for one average call, then multiply by calls_per_day and days.
- was_cut_off: compare response.get("stop_reason") with "max_tokens".

==================================================================
FIELD: Solution explanation
==================================================================
reply_text filters on block type instead of reading content[0], because Claude 5.x models think adaptively: a reply can start with a thinking block, and later in the course it can also contain tool_use blocks.

call_cost multiplies each token count by its per-million price and divides by 1,000,000. Output tokens cost 5x input on every current Claude model (Haiku 5.5: $0.10 in / $0.50 out per MTok), and thinking tokens are billed as output, so long answers are where the money goes.

monthly_cost reuses call_cost for one average call: 10,000 calls a day at 500 in + 200 out is $0.00015 per call, or $45 for a 30-day month.

was_cut_off checks stop_reason == "max_tokens": the reply hit your ceiling and is incomplete, so raise max_tokens or ask for a shorter answer.

==================================================================
FIELD: Related lecture
==================================================================
Your First Messages API Call
