# Exercise: Answer parallel tool calls the right way

**Goes with:** Parallel Tool Calls and Tool Errors. **Time:** 15–20 min. **Standard library only.**

Claude just asked for two `get_weather` calls in one turn. Write the code that answers them.

1. `build_tool_results(tool_uses, registry)` → ONE user message with a `tool_result` per call, same order, same ids. Unknown tools and exceptions become `is_error: true` results; never raise.
2. `history_problems(messages)` → a linter for your conversation history: every `tool_use` id is answered in the next user message, and `tool_result` blocks come before any text.

```bash
cd exercise
python evaluate.py starter    # 7 tests
# finish both TODOs until all 7 pass
```
Stretch: run the calls in parallel with `concurrent.futures.ThreadPoolExecutor` and add a timeout (see `travel_tools.run_all` in the lecture code).
