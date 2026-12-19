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
