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
