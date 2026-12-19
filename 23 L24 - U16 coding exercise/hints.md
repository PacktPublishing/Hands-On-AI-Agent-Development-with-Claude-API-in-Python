# Hints

1. **`get_order` content is a JSON string.** `run_tool()` puts a JSON object on `result["content"]`. Use
   `o = json.loads(result["content"])` and then `o["item"]`, `o["order_id"]`, `o["days_since_delivery"]`.
2. **Write the trace at the start of each iteration, after you have `response` and `calls`.**
   `run_agent()` already calls `record_iteration` at that point, so a finished run and a capped run both
   get a line for every model call — including the `end_turn` one.
3. **Create the folder first.** `TRACE.parent.mkdir(exist_ok=True)` before you open the file. On iteration 1,
   start a fresh file (`write_text("")` or open with `"w"` once); later iterations should append.
4. **Token counts are already on the message.** `response.usage.input_tokens` and `response.usage.output_tokens`.
   Tool ids are `[c.id for c in calls]`.
5. **Don't dump the messages.** Iteration, stop reason, ids, and tokens are enough. A key or a prompt must
   never land in `traces/`.
