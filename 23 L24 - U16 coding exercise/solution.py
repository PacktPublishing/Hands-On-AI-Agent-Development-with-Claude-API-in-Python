"""U16 coding exercise: facts in the partial answer, and a JSONL trace of the loop.

The loop is already written: call the model, and if stop_reason is tool_use, run every
tool_use block, send one tool_result per id in ONE user turn, and go around again until
end_turn or MAX_ITERATIONS.

Your job is to finish two helpers:
  - facts_from(): one useful line per tool result, for the honest partial answer
  - record_iteration(): one JSON line per model call, written to traces/loop.jsonl

Everything here is self-contained: standard library only, no network, no Anthropic SDK.
A small in-file fake model plays the blender/kettle script from the lecture.
"""
import json
from pathlib import Path

MAX_ITERATIONS = 5
TRACE = Path("traces/loop.jsonl")
QUESTION = ("I bought a blender and a kettle recently. The kettle's lid is cracked and the blender "
            "stopped working. Can I return them?")

# ------------------------------------------------------------------ a tiny Acme Home store (same data as the lecture)
from datetime import date
TODAY = date(2026, 11, 15)
ORDERS = {
    "A-1042": {"item": "countertop blender", "delivered": date(2026, 10, 6), "status": "delivered"},
    "A-1057": {"item": "gooseneck electric kettle", "delivered": date(2026, 10, 28), "status": "delivered"},
    "A-1063": {"item": "linen tea towels (set of 4)", "delivered": None, "status": "shipped"},
}
POLICIES = {
    "returns": "Returns\n30-day window, full refund if unused, original packaging.",
    "warranty": "Warranty\n1-year coverage: repair or replacement at no cost for defects.",
}


def get_order(order_id):
    o = ORDERS[order_id]
    days = (TODAY - o["delivered"]).days if o["delivered"] else None
    return {"order_id": order_id, "item": o["item"], "status": o["status"],
            "days_since_delivery": days}


def run_tool(tool_use_id, name, args):
    """Always returns a tool_result dict. Never raises."""
    try:
        if name == "list_recent_orders":
            content = [{"order_id": oid, "item": o["item"]} for oid, o in
                       sorted(ORDERS.items(), reverse=True)]
        elif name == "get_order":
            content = get_order(args["order_id"])
        elif name == "lookup_policy":
            content = POLICIES[args["topic"]]
        else:
            return {"type": "tool_result", "tool_use_id": tool_use_id, "content": f"{name} is not available.",
                    "is_error": True}
        return {"type": "tool_result", "tool_use_id": tool_use_id, "content": json.dumps(content) if not isinstance(content, str) else content}
    except Exception as e:
        return {"type": "tool_result", "tool_use_id": tool_use_id, "content": f"the {name} tool failed",
                "is_error": True}


# ------------------------------------------------------------------ in-file fake model (not Claude; a fixed script)
class Block(dict):
    __getattr__ = dict.get


class FakeMessage:
    def __init__(self, content, stop_reason, usage):
        self.content, self.stop_reason, self.usage = content, stop_reason, usage


class _Usage(dict):
    __getattr__ = dict.get


def _tool(call_no, i, name, args):
    return Block({"type": "tool_use", "id": f"toolu_{call_no}_{i}", "name": name, "input": args})


def _text(s):
    return Block({"type": "text", "text": s})


class FakeClient:
    """Drop-in for the lecture's FakeClient: .messages.create(...) returns a FakeMessage."""

    def __init__(self):
        self.messages, self._calls = self, 0

    def create(self, **kw):
        self._calls += 1
        names = []
        for m in kw.get("messages", []):
            blocks = m["content"] if isinstance(m.get("content"), list) else []
            for b in blocks:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    # find the matching tool_use name from the previous assistant turn
                    pass
            if m.get("role") == "assistant":
                for b in (m["content"] if isinstance(m["content"], list) else []):
                    if getattr(b, "type", None) == "tool_use" or (isinstance(b, dict) and b.get("type") == "tool_use"):
                        names.append(b["name"] if isinstance(b, dict) else b.name)
        if "list_recent_orders" not in names:
            stop, content = "tool_use", [_text("Let me pull up your recent orders."),
                                         _tool(self._calls, 1, "list_recent_orders", {"limit": 5})]
        elif "get_order" not in names:
            stop, content = "tool_use", [_text("Found them. Checking both orders and the policies."),
                                         _tool(self._calls, 1, "get_order", {"order_id": "A-1057"}),
                                         _tool(self._calls, 2, "get_order", {"order_id": "A-1042"}),
                                         _tool(self._calls, 3, "lookup_policy", {"topic": "returns"}),
                                         _tool(self._calls, 4, "lookup_policy", {"topic": "warranty"})]
        else:
            stop, content = "end_turn", [_text("Kettle A-1057 is inside the 30-day window; blender A-1042 is on warranty.")]
        usage = _Usage(input_tokens=80 * self._calls, output_tokens=40 * self._calls)
        return FakeMessage(content, stop, usage)


# ------------------------------------------------------------------ the two exercise hooks
def facts_from(name, args, result):
    """Return a one-line fact learned from this tool result, for the partial answer.

    For a successful get_order, return exactly:
        '{item} {order_id}: delivered {days_since_delivery} days ago'
    For a refused call (is_error), say the tool was refused.
    For other tools, a short summary is fine.

    The starter returns just the tool name and args — that's not enough.
    """
    if result.get("is_error"):
        return f"{name}: refused ({result['content'][:60]})"
    if name == "get_order":
        o = json.loads(result["content"])
        return f"{o['item']} {o['order_id']}: delivered {o['days_since_delivery']} days ago"
    if name == "lookup_policy":
        body = result["content"]
        # content may be a JSON string of the policy text, or the raw text
        try:
            body = json.loads(body)
        except (TypeError, json.JSONDecodeError):
            pass
        first = str(body).splitlines()[1] if "\n" in str(body) else str(body)[:70]
        return f"{args['topic']} policy: {first[:70]}"
    return f"{name}: {str(result.get('content', ''))[:70]}"


def record_iteration(iteration, response, calls):
    """Append one JSON line to traces/loop.jsonl for this model call.

    Fields: iteration, stop_reason, tool_use_ids, input_tokens, output_tokens.
    No API key, no message bodies. Create traces/ if needed.

    The starter does nothing, so the trace file is missing.
    """
    TRACE.parent.mkdir(exist_ok=True)
    if iteration == 1:
        TRACE.write_text("")
    with TRACE.open("a") as f:
        f.write(json.dumps({
            "iteration": iteration,
            "stop_reason": response.stop_reason,
            "tool_use_ids": [c.id for c in calls],
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }) + "\n")


# ------------------------------------------------------------------ the loop (already written — don't change the control flow)
def run_agent(client, question, max_iterations=MAX_ITERATIONS):
    TRACE.parent.mkdir(exist_ok=True)
    if TRACE.exists():
        TRACE.unlink()
    messages, learned = [{"role": "user", "content": question}], []
    for iteration in range(1, max_iterations + 1):
        response = client.messages.create(messages=messages)
        calls = [b for b in response.content if (b.type if not isinstance(b, dict) else b.get("type")) == "tool_use"]
        record_iteration(iteration, response, calls)
        if response.stop_reason == "end_turn":
            return "".join((b.text if not isinstance(b, dict) else b.get("text", ""))
                           for b in response.content
                           if (b.type if not isinstance(b, dict) else b.get("type")) == "text")
        if response.stop_reason != "tool_use":
            break
        messages.append({"role": "assistant", "content": response.content})
        results = []
        for call in calls:
            result = run_tool(call.id, call.name, call.input)
            results.append(result)
            learned.append(facts_from(call.name, call.input, result))
        messages.append({"role": "user", "content": results})
    return ("I stopped before finishing (step limit). Here's what I found so far:\n" +
            "\n".join(f"  - {x}" for x in learned) +
            "\nA human agent can take it from here.")


def make_fake_client():
    return FakeClient()


if __name__ == "__main__":
    import sys
    cap = int(sys.argv[sys.argv.index("--max-iterations") + 1]) if "--max-iterations" in sys.argv else MAX_ITERATIONS
    print(run_agent(make_fake_client(), QUESTION, cap))
    if TRACE.exists():
        print(f"\n{TRACE}: {len(TRACE.read_text().splitlines())} lines")
