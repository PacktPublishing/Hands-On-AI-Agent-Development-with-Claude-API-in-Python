## Build a Cited Web Search Answer

In the lecture, one tool entry gave Claude the live web. In this exercise you write the three helpers that make that safe and readable. Everything works on plain dicts shaped like the Claude Messages API, so the tests run offline: no API key, no network, standard library only.

Complete the three functions in `exercise.py`.

### 1. `build_web_search_tool(max_uses=3, allowed_domains=None, blocked_domains=None)`

Return the tool definition dict:

- Always include `"type": "web_search_20250305"`, `"name": "web_search"` and `"max_uses"`.
- `max_uses` must be a positive `int`. Otherwise raise `ValueError`.
- Add `"allowed_domains"` or `"blocked_domains"` (as lists) only when a non-empty list is given.
- If **both** are given, raise `ValueError`. The API would return a 400 error.
- Domains are bare (`example.com`, `example.com/blog`). If a domain contains `://`, raise `ValueError`.

### 2. `render_with_citations(content)`

`content` is the response's list of blocks. Return `(answer_text, sources)`:

- Use only blocks whose `type` is `"text"`. Join their text with no separator, then strip the result.
- `"citations"` may be missing or `None`. Count only citations with `type == "web_search_result_location"`.
- Number each distinct URL in the order it is first cited, starting at 1.
- After each text block, add one marker per distinct source cited in that block, like `[1][2]`.
- `sources` is a list of `{"url", "title", "cited_text"}` dicts taken from the first citation of each URL, in number order.

### 3. `search_report(response)`

Return `{"queries": [...], "errors": [...], "web_search_requests": n}`:

- `queries`: the `input["query"]` of each `server_tool_use` block named `web_search`, in order.
- `errors`: the `error_code` of each `web_search_tool_result` block whose `content` is a dict of type `web_search_tool_result_error`. A failed search still comes back with HTTP 200.
- `web_search_requests`: `response["usage"]["server_tool_use"]["web_search_requests"]`, or `0` if any part of that path is missing.

You're done when all tests pass.
