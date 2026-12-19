# Exercise: Plan for your rate limits

**Goes with:** Rate Limits. **Time:** 10–15 min. **Standard library only, no API key.**

1. `binding_limit(rpm, itpm, otpm, avg_input, avg_output, cache_hit=0.0)`: return `(max_requests_per_minute, "RPM" | "ITPM" | "OTPM")`. Cached input tokens do **not** count toward ITPM.
2. `kind_of_429(body)`: given the JSON body of a 429, return `"spend_cap"`, `"ramp"` or `"rate"` (look at `error.details.error_code`).
3. `wait_seconds(kind, retry_after, attempt)`: seconds to wait before retrying, or `None` for "don't retry". Spend cap: never retry. Otherwise honour `retry-after`; without it, back off 1, 2, 4 ... capped at 30.

```bash
cd exercise
python evaluate.py starter    # 8 tests
python evaluate.py solution   # 8/8 OK
```
Numbers in the tests are Claude Haiku 5.5's Start-tier limits on 22 Nov 2026: 4,000 RPM, 2,000,000 ITPM, 400,000 OTPM.
