# Cheat sheet: Parallel Tool Calls and Tool Errors (anthropic 2.12.0, checked 21 Nov 2026)

**Detect**: `msg.stop_reason == "tool_use"` and there may be **several** `tool_use` blocks in `msg.content`.

**Answer: one user message, all results, results first**
```python
calls = [b for b in msg.content if b.type == "tool_use"]
results = run_all(calls)                       # concurrent, same order
messages.append({"role": "assistant", "content": msg.content})
messages.append({"role": "user", "content": results})   # no text before the tool_results
```
**A tool_result**
```python
{"type": "tool_result", "tool_use_id": call.id, "content": "Paris: light rain, 11 C"}
{"type": "tool_result", "tool_use_id": call.id, "is_error": True, "content": "get_weather failed: ... Don't guess."}
```
**Rules**
- Every `tool_use` id gets exactly one `tool_result` in the next user message.
- Never let a tool exception escape the loop: convert to `is_error`.
- Put a timeout on every tool; say "unavailable", never invent a value.
- Allowlist tool names; refuse anything else with `is_error`.
- Cap the loop (`MAX_STEPS`) and return a truthful partial.
- One call at a time: `tool_choice={"type": "auto", "disable_parallel_tool_use": True}` (inside `tool_choice`, not top level).

**Quiz**
1. Claude returns 3 tool_use blocks. How many user messages do you send back? **One, with 3 tool_results.**
2. A tool throws. Best response? **A tool_result with is_error: true describing the failure.**
3. Where does `disable_parallel_tool_use` go? **Inside the `tool_choice` object.**
