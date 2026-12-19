**build_web_search_tool** validates first, then builds. It rejects a non-positive or non-int `max_uses`, both domain lists at once (a 400 at the API), and any domain with a scheme. It always sets type, name and max_uses, and adds a domain list only when one is non-empty.

**render_with_citations** walks the blocks once. It skips anything that isn't text, keeps a `url -> number` map so each source is numbered on first use, and appends that block's distinct numbers right after its text. Then it joins and strips.

**search_report** reads the queries from `server_tool_use` blocks and the error codes from `web_search_tool_result` blocks whose content is an error object rather than a list. It reads the billed search count from `usage.server_tool_use`, defaulting to 0.

In a real app you pass `build_web_search_tool(...)` in `tools=[...]` and call the other two on `response.model_dump()`.
