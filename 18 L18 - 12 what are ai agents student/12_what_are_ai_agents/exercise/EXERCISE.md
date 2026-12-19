# Exercise: Write the agent loop

**Goes with:** What are AI Agents. **Time:** 15 min. **Standard library only, no API key.**

Implement `agent_loop(call_model, run_tool, question, max_steps=5)`.

- `call_model(messages)` returns a response dict: `{"stop_reason": ..., "content": [blocks]}` (the tests fake Claude).
- `run_tool(name, input)` returns a string, or raises an exception.

Rules (the same ones the course's Bounded Agentic Loop lecture uses):
1. `stop_reason == "end_turn"`: return the joined text blocks.
2. `stop_reason == "tool_use"`: append the assistant turn **unchanged**, run **every** `tool_use` block, and send **all** results back in **one** user turn, one `tool_result` per `tool_use_id`.
3. A tool that raises becomes a `tool_result` with `"is_error": True`. The loop keeps going.
4. Never call the model more than `max_steps` times. When the cap hits, return a string that starts with `"Stopped after"`.
5. Any other stop reason (`max_tokens`, `refusal`, ...): return a string that starts with `"Stopped early"`.

```bash
cd exercise
python evaluate.py starter    # 7 tests
python evaluate.py solution   # 7/7 OK
```
