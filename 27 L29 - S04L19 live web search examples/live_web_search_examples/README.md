# Live Web Search with Claude: examples

Runnable code for the "Live Web Search with Claude" lecture. Anthropic runs the searches; you add one tool entry.

Checked on 21 November 2026 against the Claude docs and the `anthropic` Python SDK 2.12.0. The default model is `claude-haiku-5-5`. Set the `CLAUDE_MODEL` environment variable to use another.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt    # anthropic==2.12.0
export ANTHROPIC_API_KEY=...       # set it in your shell, never in a file you share
```

Your org admin must not have turned web search off in the Claude Console. Each live run does a few searches, which is a few cents at $10 per 1,000 searches plus tokens (price checked 21 Nov 2026).

## What's here

| File | What it shows | Run |
|---|---|---|
| `web_search_demo.py` + `citations.py` | The exact demo from the video: allowlist run, `--blocked` run, custom `--question`, a bounded `pause_turn` loop, numbered sources, and a usage line | `python web_search_demo.py`, `python web_search_demo.py --blocked`, `python web_search_demo.py --question "..."` |
| `examples/01_basic_search.py` | The smallest web search call, with the queries Claude ran printed | `python examples/01_basic_search.py` |
| `examples/02_domain_allowlist.py` | `allowed_domains` vs `blocked_domains` (never both), with bare domains | `python examples/02_domain_allowlist.py [--blocked]` |
| `examples/03_citations.py` | Answer text with `[n]` markers and a de-duplicated source list | `python examples/03_citations.py --offline` (no key needed) |
| `examples/04_max_uses_and_errors.py` | `max_uses=1`, the `max_uses_exceeded` error block, `web_search_requests` and `pause_turn` | `python examples/04_max_uses_and_errors.py` |
| `examples/sample_response.json` | A trimmed web search response for offline study | |
| `tests/` | Offline tests: the real SDK client with a mocked HTTP transport. No key and no network | `pip install -r requirements-dev.txt && pytest -q` |

## Key facts

- Tool: `{"type": "web_search_20250305", "name": "web_search", "max_uses": 3}` goes in `tools=[...]`. Newer versions (`web_search_20260209`, `web_search_20260318`) add dynamic filtering and response inclusion on supported models.
- `allowed_domains` or `blocked_domains`, never both, or you get a 400. Domains are bare: `example.com` or `example.com/blog`.
- Citations (`web_search_result_location`) carry `url`, `title` and up to 150 characters of `cited_text`. Show them to your users.
- Search errors come back as HTTP 200 with a `web_search_tool_result_error` block (for example `max_uses_exceeded`). They don't raise exceptions.
- `stop_reason == "pause_turn"`: send the assistant content back unchanged, encrypted fields included, and call again. Bound the loop.
- `usage.server_tool_use.web_search_requests` is the number of searches you're billed for.

Docs: https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool
