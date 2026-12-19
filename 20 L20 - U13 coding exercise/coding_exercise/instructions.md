# Coding Exercise: Send the tool result back

In U13 you saw one full tool-call round trip. Claude doesn't run anything. It answers with
`stop_reason: "tool_use"` and a `tool_use` block. **Your code** runs the tool and sends the result back
in the next **user** turn.

`exercise.py` already has a tiny Acme Home store (`ORDERS`, `get_order()`), the `tool_use` block from the
lecture (`TOOL_USE_BLOCK`), and two empty functions. In the real code, a `tool_use` block is an object
from the SDK. Here it's a plain dict with the same fields:

```python
{"type": "tool_use", "id": "toolu_01D7FLrfh4GYq7yT1ULFeyMV", "name": "get_order", "input": {"order_id": "A-1057"}}
```

## Your task

Implement two functions in `exercise.py`:

1. **`build_tool_result_message(tool_use_block, result)`**. It returns the user turn that answers the
   `tool_use` block with a successful result. `result` is whatever the tool returned (for example the dict
   from `get_order("A-1057")`).
   - `"role"` is `"user"`.
   - `"content"` is a list holding **exactly one** block, a `"tool_result"`. No text block, before or after.
   - The block's `"tool_use_id"` is **exactly** the `id` of the `tool_use_block` you were given. Read it from
     the block; never hardcode it.
   - The block's `"content"` is the result as a **JSON string** (`json.dumps(result)`).
   - Don't add `is_error` to a successful result.
2. **`build_error_message(tool_use_block, error_text)`**. It's the same shape, but for when the tool failed
   (for example, the order doesn't exist):
   - same `role`, a single `tool_result`, the same exact `tool_use_id`
   - `"content"` is `error_text` as a plain string
   - `"is_error": True`

Don't change `get_order()` or the store data.

## Done when...

- Your message has `"role": "user"` and one `tool_result` block, with nothing before it.
- Its `tool_use_id` matches the block's `id` exactly, for **any** id, not just the one from the lecture.
- Its `content` parses with `json.loads()` back to the tool's result (for A-1057, the kettle, $59.00,
  delivered on 2026-10-28, 18 days ago).
- The error version has `"is_error": True` and carries your error text unchanged.
- Your functions return a new dict and don't modify the `tool_use_block` you were given.

Standard library only; no network. Nothing here calls Claude. The tests check the message you build, which is
exactly what the real API checks before it accepts your next request.
