"""A bounded agent loop that handles parallel tool calls and tool errors."""
import argparse
import os
import sys
import time

import anthropic

import travel_tools as tt

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
MAX_STEPS = 5
SYSTEM = ("You are a travel assistant. Use the tools. When several lookups are independent, "
          "call them all in the same turn. If a tool returns an error, say what you couldn't get; never guess.")


def as_dict(block):
    return {"type": "tool_use", "id": block.id, "name": block.name, "input": block.input}


def run_agent(client, question: str, max_steps: int = MAX_STEPS, timeout_s: float = 2.0, log=print):
    messages = [{"role": "user", "content": question}]
    for step in range(1, max_steps + 1):
        msg = client.messages.create(model=MODEL, max_tokens=800, system=SYSTEM,
                                     tools=tt.TOOLS, messages=messages)
        messages.append({"role": "assistant", "content": msg.content})
        calls = [as_dict(b) for b in msg.content if b.type == "tool_use"]
        if msg.stop_reason != "tool_use" or not calls:
            text = "".join(b.text for b in msg.content if b.type == "text")
            return {"status": "answered", "text": text, "steps": step}
        log(f"step {step}: Claude asked for {len(calls)} tool call(s) in ONE turn: "
            + ", ".join(f"{c['name']}({list(c['input'].values())[0]})" for c in calls))
        t0 = time.perf_counter()
        results = tt.run_all(calls, timeout_s)
        log(f"        ran them in parallel in {time.perf_counter() - t0:.2f}s; "
            f"errors: {sum(bool(r.get('is_error')) for r in results)}")
        # Rule: ALL tool_results go back in ONE user message, results first, no text before them.
        messages.append({"role": "user", "content": results})
    return {"status": "partial", "text": f"Stopped after {max_steps} steps without a final answer.",
            "steps": max_steps}


def fake_script(fail_city=None, slow=False):
    import fake_claude as f

    def script(req, n):
        msgs = req["messages"]
        if n == 1:
            calls = [f.tool_use("toolu_1", "get_weather", {"city": "Paris"}),
                     f.tool_use("toolu_2", "get_weather", {"city": "Tokyo"}),
                     f.tool_use("toolu_3", "get_local_time", {"city": "Paris"}),
                     f.tool_use("toolu_4", "get_local_time", {"city": "Tokyo"})]
            if slow:
                calls.append(f.tool_use("toolu_5", "get_flight_status", {"flight": "AF276"}))
            return f.message([f.text("I'll look those up at the same time.")] + calls, "tool_use")
        results = {r["tool_use_id"]: r for r in msgs[-1]["content"]}
        lines = []
        for tid, r in results.items():
            lines.append(("couldn't get: " + r["content"]) if r.get("is_error") else r["content"])
        return f.message([f.text("Here's what I found:\n- " + "\n- ".join(lines))])
    return script


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="?", default="What's the weather and the UTC offset in Paris and Tokyo right now?")
    ap.add_argument("--fake", action="store_true", help="offline dry run, no API key")
    ap.add_argument("--fail", help="make get_weather fail for this city (e.g. tokyo)")
    ap.add_argument("--slow", action="store_true", help="also ask for a slow flight lookup that times out")
    args = ap.parse_args()
    if args.fail:
        tt.FAIL.add(args.fail.lower())
    if args.fake:
        import fake_claude
        client = fake_claude.fake_client(fake_script(args.fail, args.slow))
    else:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            sys.exit("Set ANTHROPIC_API_KEY in your shell first (off camera), or run with --fake.")
        client = anthropic.Anthropic()
    q = args.question + (" Also check flight AF276." if args.slow and not args.fake else "")
    out = run_agent(client, q)
    print(f"\n[{out['status']} in {out['steps']} step(s)]\n{out['text']}")
