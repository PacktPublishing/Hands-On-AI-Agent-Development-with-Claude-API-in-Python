# Quiz: Live Web Search with Claude

Udemy quiz: 4 multiple-choice questions. The correct answer is marked (correct). Paste each explanation into that answer's explanation field.

---

**Q1. Who runs the searches when you add the `web_search` tool to a Messages API request?**

- A) Your code. You implement a search function and return a tool_result.
- B) Anthropic's API runs the searches and feeds the results to Claude inside the same request. (correct)
- C) The Anthropic SDK calls a search engine from your machine.
- D) Claude only suggests search queries. Your app must run them and send the results back.

Explanation: Web search is a server tool. You add one tool entry, the API runs the searches (possibly several per request), and Claude answers with citations. You write no search code.

---

**Q2. You set both `allowed_domains` and `blocked_domains` on the web search tool. What happens?**

- A) The allowlist wins and the blocklist is ignored.
- B) Claude searches the allowed domains minus the blocked ones.
- C) The request fails with a 400 error. Use one list or the other. (correct)
- D) The request succeeds but returns a web_search_tool_result_error.

Explanation: The two lists can't be combined in one request. Pick an allowlist (only these sites) or a blocklist (any site except these). Domains are bare, without https://.

---

**Q3. Claude hits the `max_uses` limit during a turn. How does the API report it?**

- A) It raises an exception in the SDK with HTTP 429.
- B) It returns HTTP 200 with a web_search_tool_result block whose content has error_code "max_uses_exceeded". (correct)
- C) It silently runs the extra searches and bills them.
- D) It returns stop_reason "pause_turn".

Explanation: Search errors don't throw. Check the web_search_tool_result blocks for error objects, and read usage.server_tool_use.web_search_requests to see how many searches ran (and were billed).

---

**Q4. A long search turn comes back with `stop_reason: "pause_turn"`. What should your code do?**

- A) Treat it as an error and retry the original request from scratch.
- B) Strip the encrypted fields and send only the text back.
- C) Send the paused assistant content back unchanged as the next assistant message and call the API again, in a bounded loop. (correct)
- D) Raise max_tokens and resend the user message.

Explanation: Pass the assistant content back exactly as received, encrypted content included, and the turn continues. Bound the loop so it can't run forever.
