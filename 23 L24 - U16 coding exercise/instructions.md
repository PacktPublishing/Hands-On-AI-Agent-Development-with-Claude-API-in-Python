# Coding Exercise: Facts at the cap, and a JSONL trace

In U16 you wrote a bounded agentic loop: call the model, and if `stop_reason` is `tool_use`, run every
`tool_use` block, send one `tool_result` per id in a single user turn, and loop until `end_turn` or
`MAX_ITERATIONS`.

The loop in `exercise.py` already does that, against an in-file fake model (no network, no SDK) that
replays the blender-and-kettle script from the lecture. Two helpers are unfinished.

## Your task

1. **Implement `facts_from(name, args, result)`.**
   - For a successful `get_order`, return exactly `{item} {order_id}: delivered {days_since_delivery} days ago`.
     You'll `json.loads` the result's `content` to get those fields.
   - For a refused call (`is_error`), say the tool was refused.
   - For other tools, a short summary is fine.
2. **Implement `record_iteration(iteration, response, calls)`.**
   Append one JSON line to `traces/loop.jsonl` with `iteration`, `stop_reason`, `tool_use_ids`,
   `input_tokens`, and `output_tokens`. Create the `traces/` folder if needed. No API key, no message bodies.

Don't change `run_agent()`'s control flow. It already calls your two helpers in the right places.

## The checks your code must pass

- `run_agent(client, QUESTION, max_iterations=2)` includes `gooseneck electric kettle A-1057: delivered 18 days ago` and `countertop blender A-1042: delivered 40 days ago`.
- A full `run_agent(client, QUESTION)` writes exactly 3 lines to `traces/loop.jsonl`, with stop reasons `tool_use`, `tool_use`, `end_turn`, and 1 / 4 / 0 tool ids.
- A capped run writes 2 lines.
- The lecture path still finishes and mentions both order IDs.
- Nothing in the trace file looks like a key.

Standard library only; no network.
