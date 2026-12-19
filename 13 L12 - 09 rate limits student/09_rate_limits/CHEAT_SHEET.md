# Cheat sheet: Rate Limits (anthropic 2.12.0, checked 22 Nov 2026)

**Two kinds of limits** (organization-wide, by usage tier)
| Tier | Monthly spend cap | Haiku 5.5 RPM | ITPM | OTPM |
|---|---|---|---|---|
| Evaluation | lower, while history builds | below standard | | |
| Start | $500 | 4,000 | 2,000,000 | 400,000 |
| Build | $1,000 | 10,000 | 5,000,000 | 1,000,000 |
| Scale | $200,000 | 13,000 | 10,000,000 | 2,000,000 |
| Custom | none (arranged with sales) | custom | | |
Your real limits: Console → Rate limits (`platform.claude.com/usage/limits`), or the response headers.

**Read your limits live**
```python
raw = client.messages.with_raw_response.create(model="claude-haiku-5-5", max_tokens=16, messages=[...])
raw.headers["anthropic-ratelimit-requests-remaining"]
raw.headers["anthropic-ratelimit-input-tokens-remaining"]
msg = raw.parse()
```
**Rules that matter**
- Token bucket: capacity refills continuously; a 1-second burst can 429.
- Cached input tokens (`cache_read_input_tokens`) do **not** count toward ITPM. `max_tokens` does not count toward OTPM.
- The SDK retries 429 and 5xx twice by default and honours `retry-after` (`max_retries=` to change).

**Three 429s** (all `rate_limit_error`; tell them apart by `error.details.error_code`)
| Kind | Signal | Do |
|---|---|---|
| Rate limit | `retry-after` header | wait, retry |
| Ramp limit | `ramp_limit_exceeded` | wait, then grow ≤1 step/minute |
| Spend cap | `enforced_spend_limit_reached`, no `retry-after` | don't retry; raise the limit / tier. Resumes 00:00 UTC on the 1st |

**Quiz (3 Qs)**
1. Which limit usually binds first for RAG-style prompts? **Input tokens per minute.**
2. Do prompt-cache reads count toward ITPM? **No.**
3. A 429 with `enforced_spend_limit_reached`: retry? **No.**
