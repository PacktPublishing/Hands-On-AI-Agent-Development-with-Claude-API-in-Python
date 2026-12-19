# Hints

1. **There is no "tool" role.** Tool results go back in a message with `"role": "user"`.
2. **Copy the id, don't type it.** Use `tool_use_block["id"]`. One wrong character and the real API returns a 400.
   The tests use random ids, so a hardcoded id fails.
3. **`content` is a list of blocks.** Even with one result it's `[{...}]`, not a bare dict.
4. **The tool's output must be a string.** `json.dumps(result)` turns the dict from `get_order()` into the JSON
   string the API expects.
5. **Results come first.** If you ever add text to this turn, it goes *after* the `tool_result` blocks.
   For this exercise, send only the result.
6. **Errors are results too.** A failed tool still gets exactly one `tool_result` with the same id. Add
   `"is_error": True` and pass `error_text` as the content. Write error text for the model, e.g.
   "No order A-1057 on this account. Ask the customer to check the ID, or call list_recent_orders."
