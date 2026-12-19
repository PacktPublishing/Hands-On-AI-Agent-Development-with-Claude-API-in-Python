# Cheat sheet: Streaming, Errors, and Usage (anthropic 2.12.0, checked 21 Nov 2026)

**Stream**
```python
with client.messages.stream(model="claude-haiku-5-5", max_tokens=300, messages=[...]) as stream:
    for chunk in stream.text_stream:
        print(chunk, end="", flush=True)
    final = stream.get_final_message()   # .stop_reason, .usage, .content
```
**Retries and timeouts**
```python
client = anthropic.Anthropic(max_retries=3, timeout=30.0)   # default max_retries=2
```
| Error | Status | Retry? | Fix |
|---|---|---|---|
| `BadRequestError` | 400 | No | Fix the request (schema, params) |
| `AuthenticationError` | 401 | No | Check `ANTHROPIC_API_KEY` (never print it) |
| `NotFoundError` | 404 | No | Check the model name |
| `RateLimitError` | 429 | Yes, backoff | Slow down; honour `retry-after` |
| `InternalServerError` / `OverloadedError` | 5xx / 529 | Yes, backoff | SDK retries automatically |
| `APITimeoutError` | — | Maybe | Raise `timeout` or stream long outputs |
| `APIConnectionError` | — | Yes | Network issue |

**Usage and cost**
- `msg.usage.input_tokens`, `.output_tokens`, `.cache_creation_input_tokens`, `.cache_read_input_tokens`
- Haiku 5.5: $0.10 input / $0.50 output per million tokens (prompts ≤100k tokens); $0.50 / $2.50 above 100k.
- `client.messages.count_tokens(model=..., messages=...)` estimates input tokens before you send.
- Log: model, tokens, stop_reason, latency, cost, request_id. **Never** log keys; avoid logging user prompts.
- `stop_reason == "max_tokens"` → the answer was cut off.

**Quiz (3 Qs)**
1. Which status should you NOT retry? (a) 429 (b) 529 (c) **404** (d) 503
2. What does `stream.get_final_message()` give you? **The full Message incl. usage and stop_reason.**
3. Where does input cost come from in `usage`? **input_tokens + cache writes + cache reads, each at its own price.**
