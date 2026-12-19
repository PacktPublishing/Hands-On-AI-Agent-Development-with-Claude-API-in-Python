"""The whole idea of an agent in ~40 lines: Claude + tools + a loop + a hard stop.

    call Claude -> stop_reason "tool_use"? run every tool it asked for -> send ALL results back
    in one user turn -> call Claude again ... until "end_turn", or until MAX_STEPS, where we stop
    and say honestly what we did. Same shape as "The Bounded Agentic Loop" later in the course.

Run:  python agent_loop.py --fake                  (offline, finishes in 3 calls)
      python agent_loop.py --fake --max-steps 2    (offline, hits the cap -> honest partial answer)
      python agent_loop.py                         (real API, needs ANTHROPIC_API_KEY)
"""
import argparse
import json
import os
import sys

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
MAX_STEPS = 5                      # OUR cap on model calls. The API will not stop a runaway loop for us.
QUESTION = "Can I still return orders A1001 and A1002?"

ORDERS = {"A1001": {"item": "kettle", "category": "kitchen", "days_since_delivery": 12, "opened": True},
          "A1002": {"item": "headphones", "category": "electronics", "days_since_delivery": 41, "opened": False}}
POLICIES = {"kitchen": "Returns within 30 days of delivery, opened items accepted.",
            "electronics": "Returns within 30 days of delivery if unopened."}

TOOLS = [
    {"name": "get_order", "description": "Look up one order by its ID (like A1001). Returns item, category, "
     "days since delivery and whether it was opened.",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}},
    {"name": "get_return_policy", "description": "Return policy text for a product category.",
     "input_schema": {"type": "object", "properties": {"category": {"type": "string",
                      "enum": sorted(POLICIES)}}, "required": ["category"]}},
]


def run_tool(name, args):
    """Your code runs the tool, not Claude. Errors go back to Claude as is_error, they don't crash the loop."""
    if name == "get_order" and args.get("order_id") in ORDERS:
        return json.dumps(ORDERS[args["order_id"]]), False
    if name == "get_return_policy" and args.get("category") in POLICIES:
        return POLICIES[args["category"]], False
    return f"Unknown tool or bad input: {name}({json.dumps(args)})", True


def run_agent(client, question=QUESTION, max_steps=MAX_STEPS, log=print):
    messages = [{"role": "user", "content": question}]
    done = []
    for step in range(1, max_steps + 1):
        response = client.messages.create(model=MODEL, max_tokens=2048, tools=TOOLS, messages=messages)
        calls = [b for b in response.content if b.type == "tool_use"]
        log(f"[{step}/{max_steps}] stop_reason={response.stop_reason:8} tool calls={len(calls)}")
        if response.stop_reason != "tool_use":
            if response.stop_reason == "end_turn":
                return "".join(b.text for b in response.content if b.type == "text")
            return f"Stopped early (stop_reason={response.stop_reason}). Checked so far: {done}"
        messages.append({"role": "assistant", "content": response.content})     # the whole turn, unchanged
        results = []
        for call in calls:
            output, is_error = run_tool(call.name, call.input)
            log(f"        {call.name}({json.dumps(call.input)}) -> {output[:60]}")
            results.append({"type": "tool_result", "tool_use_id": call.id, "content": output, "is_error": is_error})
            done.append(f"{call.name}({json.dumps(call.input)})")
        messages.append({"role": "user", "content": results})                   # ALL results, ONE user turn
    return f"I stopped after {max_steps} steps without a final answer. Checked so far: {', '.join(done)}."


def fake_client():
    import fake_claude as f
    return f.fake_client([
        f.message([f.thinking(), f.tool_use("toolu_1", "get_order", {"order_id": "A1001"}),
                   f.tool_use("toolu_2", "get_order", {"order_id": "A1002"})], "tool_use"),
        f.message([f.tool_use("toolu_3", "get_return_policy", {"category": "kitchen"}),
                   f.tool_use("toolu_4", "get_return_policy", {"category": "electronics"})], "tool_use"),
        f.message([f.text("A1001 (kettle): yes. It's 12 days since delivery and kitchen items can be returned "
                          "opened within 30 days. A1002 (headphones): no. It's 41 days since delivery, past the "
                          "30-day window.")]),
    ])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true")
    ap.add_argument("--max-steps", type=int, default=MAX_STEPS)
    a = ap.parse_args()
    if a.fake:
        client = fake_client()
    else:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            sys.exit("Set ANTHROPIC_API_KEY in your shell first (off camera), or run with --fake.")
        client = anthropic.Anthropic()
    print(f"Q: {QUESTION}\n")
    print("\nA:", run_agent(client, max_steps=a.max_steps))
