# Lab: Build an MCP server (stdio)

Course: Claude API in Python: Build AI Agents and RAG Apps. Goes with the lecture "What is MCP".

You build a small IT-ops MCP server with the official MCP Python SDK (`mcp` 2.x) and a client that
launches it over stdio, exactly the way a host such as Claude Desktop or an IDE does.

- `ops_server.py`: the server. Tasks 2 and 3: two tools, one resource, one prompt.
- `client.py`: the client. Task 4: list the tools and call `check_disk` over stdio.
- `tests/test_lab.py`: 9 checks. All fail until you finish the TODOs.
- `HINTS.txt`: hints if you get stuck.

No API key and no internet connection are needed after `pip install`. Python 3.10 or newer.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 -m pytest -q          # 9 passed when you're done
python3 client.py web01       # launches the server and checks a host
```
