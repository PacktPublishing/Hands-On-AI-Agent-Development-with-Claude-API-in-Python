# What is MCP — lecture code

Claude API in Python: Build AI Agents and RAG Apps (Udemy 6004036). `anthropic==2.12.0`, model `claude-haiku-5-5`, official MCP Python SDK `mcp==2.3.0` (Python 3.10+).

```bash
pip install -r requirements.txt
python mcp_client_demo.py                       # MCP client launches ops_server.py over stdio. No key.
export ANTHROPIC_API_KEY=sk-ant-XXXX            # placeholder: set your real key off camera
python mcp_to_claude.py                         # Claude uses the MCP server's tool through tool use
python mcp_to_claude.py --fake                  # offline, scripted Claude
pytest -q                                       # 5 offline tests
```
- `ops_server.py`: a read-only MCP server (1 tool, 1 resource template, 1 prompt). Try `mcp dev ops_server.py` (needs `pip install "mcp[cli]"`) for the MCP Inspector.
- `exercise/`: bridge MCP to Claude tool use (8 tests, standard library only).
- `lab/`: Udemy Labs package. Build an IT-ops MCP server over stdio (9 tests). See `lab/LAB_PASTE_GUIDE.md`.
