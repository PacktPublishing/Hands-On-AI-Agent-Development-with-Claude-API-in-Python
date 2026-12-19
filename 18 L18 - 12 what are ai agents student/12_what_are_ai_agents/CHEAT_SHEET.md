# Cheat sheet: What are AI Agents (anthropic 2.12.0, checked 22 Nov 2026)

**Workflow vs agent** (Anthropic, "Building effective agents")
- Workflow: Claude + tools along code paths **you** define. Predictable, cheaper, easier to test. Default to this.
- Agent: **Claude** decides which tool, in what order, and when it's done. Use it when you can't write the steps down.

**The agent loop** (one model + tools + a loop + a cap)
```python
for step in range(MAX_STEPS):                       # OUR cap: the API won't stop a runaway loop
    r = client.messages.create(model="claude-haiku-5-5", max_tokens=2048, tools=TOOLS, messages=messages)
    if r.stop_reason == "end_turn":
        return "".join(b.text for b in r.content if b.type == "text")
    if r.stop_reason != "tool_use":
        return f"Stopped early ({r.stop_reason})"   # max_tokens, refusal, ...: don't pretend
    messages.append({"role": "assistant", "content": r.content})          # unchanged (thinking too)
    results = [{"type": "tool_result", "tool_use_id": c.id, "content": out, "is_error": err}
               for c in r.content if c.type == "tool_use" for out, err in [run_tool(c.name, c.input)]]
    messages.append({"role": "user", "content": results})                # ALL results, ONE turn
return "I stopped after MAX_STEPS steps. Here's what I checked: ..."
```
**Rules**
- Run every `tool_use` block; return one `tool_result` per id, in one user turn.
- Tool errors go back as `is_error: True`; Claude can recover.
- Memory and RAG = more context and more tools, not more models.
- Latency adds up per step: fewer steps, parallel tools, stream the final answer, fast model.

**Quiz (3 Qs)**
1. What `stop_reason` means "run my tools"? **`tool_use`.**
2. Who runs a client tool's code? **Your application, never Claude.**
3. Why cap the loop? **Cost/time: the API won't stop a runaway loop; return an honest partial answer.**
