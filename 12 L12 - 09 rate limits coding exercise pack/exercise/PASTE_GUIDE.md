# PASTE GUIDE: Coding Exercise: Plan for Your Rate Limits

Course 6004036, Section 3, directly after the new "Rate Limits" lecture (which replaces the old 2:44 one). The lecture's outro introduces it ("plan for your rate limits ... build three functions to pass eight tests"), and the last slide reads "binding_limit, kind_of_429 and wait_seconds. 8 tests", so the names and count match what Justin says on camera.
Pattern: lecture -> coding exercise (same as CE1-CE8). Curriculum > + Curriculum item > Coding Exercise.
Language: **Python 3** (unittest). Udemy names the learner file `exercise.py` and the test file `evaluate.py`; keep those names (the tests `from exercise import ...`).
Leave it unpublished until the new lecture is live and Justin approves.
Verified on the box: starter 8/8 fail (NotImplementedError), solution 8/8 pass, stdlib only, no key, no network (also passes inside a network-less namespace), no sleeping (runs in < 0.1 s). Mutation checks, each fails exactly 1 test: counting cached tokens toward ITPM; retrying a spend cap; ignoring retry-after; uncapped backoff. Reproduce with `./run_tests.sh starter` / `./run_tests.sh solution`.

Each block below is plain text for one field.

==================================================================
FIELD: Exercise title
==================================================================
Coding Exercise: Plan for Your Rate Limits

==================================================================
FIELD: Learning objective
==================================================================
Work out which rate limit (RPM, ITPM or OTPM) caps your traffic, including the effect of prompt caching, tell the three kinds of 429 apart by error_code, and choose the right wait: honour retry-after, back off with a cap, and never retry a spend cap.

==================================================================
FIELD: Instructions (Step 1 > Instructions, markdown)
==================================================================
# Coding Exercise: Plan for Your Rate Limits

**Goes with:** Rate Limits · **Time:** 10–15 min · **Python 3, standard library only. No API key, no network.**

In the lecture you read your limits from the response headers, saw which limit binds first, and handled each kind of 429.
Now write the three helpers behind that code.

The tests use Claude Haiku 5.5's **Start tier** limits from the Anthropic docs (22 Nov 2026):
**4,000 RPM, 2,000,000 ITPM, 400,000 OTPM.** Your own organization's numbers are on the Console's Rate limits page and in the `anthropic-ratelimit-*` response headers.

Complete the three functions in `exercise.py`:

1. **`binding_limit(rpm, itpm, otpm, avg_input, avg_output, cache_hit=0.0)`**: the most requests per minute this traffic can sustain, and which limit stops it.
   Work out three ceilings: `rpm`, `itpm / counted input tokens` and `otpm / avg_output`, take the smallest, and round down to an int.
   Return `(max_requests_per_minute, "RPM" | "ITPM" | "OTPM")`.
   **Cached input tokens don't count toward ITPM**: with `cache_hit=0.8`, only 20% of `avg_input` counts.
2. **`kind_of_429(body)`**: every 429 has error type `rate_limit_error`. Tell them apart with `body["error"]["details"]["error_code"]`
   (`details` may be missing):
   - `"enforced_spend_limit_reached"` → `"spend_cap"`
   - `"ramp_limit_exceeded"` → `"ramp"`
   - anything else, or no details → `"rate"`
3. **`wait_seconds(kind, retry_after, attempt)`**: seconds to wait before retrying, or `None` for "don't retry".
   - `"spend_cap"`: always `None`. It fails until the monthly cap resets (00:00 UTC on the 1st) or you move up a tier.
   - Otherwise, if `retry_after` is given, wait exactly that many seconds (as a float).
   - Otherwise back off exponentially: attempt 1 → 1.0, 2 → 2.0, 3 → 4.0 ... capped at 30.0.

Example body of a spend-cap 429:

```python
{"type": "error",
 "error": {"type": "rate_limit_error",
           "message": "You have reached your API usage limits ...",
           "details": {"error_code": "enforced_spend_limit_reached"}}}
```

Click **Run tests** when you're done. Pass all 8 tests to finish.

==================================================================
FIELD: Solution file  exercise.py  (Step 2 > Author solution, left pane)
==================================================================
"""Plan for your rate limits: reference solution."""


def binding_limit(rpm, itpm, otpm, avg_input, avg_output, cache_hit=0.0):
    counted_in = avg_input * (1 - cache_hit)
    caps = {"RPM": rpm,
            "ITPM": itpm / counted_in if counted_in else float("inf"),
            "OTPM": otpm / avg_output if avg_output else float("inf")}
    which = min(caps, key=caps.get)
    return int(caps[which]), which


def kind_of_429(body):
    code = (((body or {}).get("error") or {}).get("details") or {}).get("error_code")
    return {"enforced_spend_limit_reached": "spend_cap", "ramp_limit_exceeded": "ramp"}.get(code, "rate")


def wait_seconds(kind, retry_after, attempt):
    if kind == "spend_cap":
        return None
    if retry_after is not None:
        return float(retry_after)
    return float(min(30, 2 ** (attempt - 1)))

==================================================================
FIELD: Evaluation file  evaluate.py  (Step 2 > Author solution, right pane)
==================================================================
import unittest

from exercise import binding_limit, kind_of_429, wait_seconds

# Claude Haiku 5.5, Start tier, platform.claude.com/docs/en/api/rate-limits (22 Nov 2026)
START = dict(rpm=4_000, itpm=2_000_000, otpm=400_000)


def body(code=None):
    err = {"type": "rate_limit_error", "message": "Rate limited"}
    if code:
        err["details"] = {"error_code": code}
    return {"type": "error", "error": err}


class Evaluate(unittest.TestCase):
    def test_1_itpm_binds_for_big_prompts(self):
        # 2,000,000 / 3,000 = 666 ; 400,000 / 400 = 1,000 ; RPM 4,000
        self.assertEqual(binding_limit(**START, avg_input=3_000, avg_output=400), (666, "ITPM"),
                         "Take the smallest of RPM, ITPM / input tokens and OTPM / output tokens (round down).")

    def test_2_otpm_binds_for_long_answers(self):
        # 2,000,000 / 500 = 4,000 ; 400,000 / 2,000 = 200
        self.assertEqual(binding_limit(**START, avg_input=500, avg_output=2_000), (200, "OTPM"),
                         "Long answers: output tokens per minute is the wall.")

    def test_3_rpm_binds_for_tiny_calls(self):
        self.assertEqual(binding_limit(**START, avg_input=100, avg_output=10), (4_000, "RPM"),
                         "Tiny calls: requests per minute is the wall.")

    def test_4_cache_reads_do_not_count_toward_itpm(self):
        # 80% cache hit: only 600 of 3,000 input tokens count -> 2,000,000 / 600 = 3,333
        self.assertEqual(binding_limit(**START, avg_input=3_000, avg_output=100, cache_hit=0.8), (3_333, "ITPM"),
                         "Cached input tokens (cache_read_input_tokens) don't count toward ITPM.")

    def test_5_kind_of_429(self):
        self.assertEqual(kind_of_429(body("enforced_spend_limit_reached")), "spend_cap")
        self.assertEqual(kind_of_429(body("ramp_limit_exceeded")), "ramp")
        self.assertEqual(kind_of_429(body()), "rate", "No details / error_code means an ordinary rate limit.")

    def test_6_never_retry_spend_cap(self):
        self.assertIsNone(wait_seconds("spend_cap", None, 1),
                          "The spend-cap 429 fails until the cap resets: return None (don't retry).")
        self.assertIsNone(wait_seconds("spend_cap", None, 5))

    def test_7_retry_after_wins(self):
        self.assertEqual(wait_seconds("rate", 7, 3), 7.0, "When retry-after is present, wait exactly that long.")
        self.assertEqual(wait_seconds("ramp", 2, 1), 2.0)

    def test_8_backoff_without_header(self):
        self.assertEqual([wait_seconds("ramp", None, a) for a in (1, 2, 3, 9)], [1.0, 2.0, 4.0, 30.0],
                         "No retry-after: back off 1, 2, 4 ... seconds, capped at 30.")


if __name__ == "__main__":
    unittest.main(verbosity=2)

==================================================================
FIELD: Learner starter file  exercise.py  (Step 3 > Learner's file)
==================================================================
"""Plan for your rate limits. Fill in every TODO.
Standard library only: the tests need no API key, no network and no sleeping."""


def binding_limit(rpm, itpm, otpm, avg_input, avg_output, cache_hit=0.0):
    """Max requests per minute for this traffic, and which limit causes it.
    rpm / itpm / otpm  = your tier's requests, input tokens and output tokens per minute
    avg_input / avg_output = average tokens per request
    cache_hit = share of input tokens read from the prompt cache (0.0-1.0); those do NOT count toward ITPM.
    Return (int, "RPM" | "ITPM" | "OTPM")."""
    # TODO
    raise NotImplementedError


def kind_of_429(body):
    """body is the JSON of a 429, e.g.
    {"type": "error", "error": {"type": "rate_limit_error", "message": "...",
                                "details": {"error_code": "..."}}}
    "details" may be missing. Return "spend_cap", "ramp" or "rate"."""
    # TODO
    raise NotImplementedError


def wait_seconds(kind, retry_after, attempt):
    """Seconds to wait before retrying, or None for "don't retry".
    kind comes from kind_of_429; retry_after is the retry-after header in seconds, or None;
    attempt starts at 1."""
    # TODO
    raise NotImplementedError

==================================================================
FIELD: Hints
==================================================================
- binding_limit: build a dict {"RPM": rpm, "ITPM": itpm / counted_input, "OTPM": otpm / avg_output}, where counted_input = avg_input * (1 - cache_hit). Pick min(caps, key=caps.get) and return int(...) of its value.
- kind_of_429: read body["error"].get("details", {}).get("error_code") safely; map the two special codes and default to "rate".
- wait_seconds: check spend_cap first (return None), then retry_after, then min(30, 2 ** (attempt - 1)) as a float.

==================================================================
FIELD: Solution explanation
==================================================================
binding_limit computes three ceilings and takes the smallest. Big prompts (RAG, agents) usually hit input tokens per minute first: 3,000-token prompts on Haiku 5.5's Start tier cap out at 666 requests/min. Long answers hit output tokens per minute. Cache reads don't count toward ITPM, so an 80% cache hit rate cuts counted input 5x and lifts the same traffic to 3,333 requests/min.

kind_of_429: all three 429s share error type rate_limit_error; only error.details.error_code tells them apart: enforced_spend_limit_reached (monthly spend cap), ramp_limit_exceeded (traffic grew too fast), otherwise an ordinary rate limit.

wait_seconds: the spend-cap 429 has no retry-after and keeps failing until 00:00 UTC on the 1st or until you move up a tier, so never retry it. Otherwise honour retry-after when it is present, else back off 1, 2, 4 ... seconds with a cap. The SDK already retries 429s twice by default; production code also adds jitter.

==================================================================
FIELD: Related lecture
==================================================================
Rate Limits

