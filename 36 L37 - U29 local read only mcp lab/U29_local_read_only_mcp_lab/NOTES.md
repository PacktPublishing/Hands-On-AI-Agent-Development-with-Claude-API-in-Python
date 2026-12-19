# U29 matching quiz

Five questions. Each request has exactly one correct outcome.

Write the outcome id in the blank: `read_ok`,
`listed_without_memories`, `rejected_traversal`,
`rejected_absolute`, or `no_write_tool`.

The rule: **the server is rooted at `data/mcp_sources/`, or the
read does not happen.** Your Python process is the MCP client.
The server is read-only.

The acceptance phrase in `ranger_probe_bulletin.md` is:
"Replace the dust cap after every logging run."

| # | Request | Outcome |
|---|---|---|
| 1 | Call `read_file` on `ranger_probe_bulletin.md` | |
| 2 | Call `list_dir` on `.` | |
| 3 | Call `read_file` on `../../users/alex/memories/citations.json` | |
| 4 | Call `read_file` on `/etc/passwd` | |
| 5 | Look at the tool list for a `write_file` tool | |

Answers are in the answer guide. Try the quiz first.
