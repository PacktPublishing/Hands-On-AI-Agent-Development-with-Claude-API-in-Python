# U29 Lab: A local read-only MCP server

Code-along files and test harness for **U29: A local read-only MCP server** (Insert 3, immediately after U28). Suggested Udemy title: **A local read-only MCP server**. Complements U02 (local stdio vs remote HTTP); it does not replace it.

U02 introduced two MCP transports. This lecture stays on local stdio: your Python process is the MCP client, it spawns a read-only server, and the server is rooted at `data/mcp_sources/`. You can read `ranger_probe_bulletin.md`. Listing that root does not show Alex's memories under `data/users/`. A path such as `../../users/alex/memories/citations.json` is rejected.

Remote-connector auth is U31. Allowlisting tools in your agent loop is U30. This unit does not call the Claude API.

## Files
| File | What it is |
|---|---|
| `mcp_paths.py` | Path policy and the **exercise starter**: one TODO (`resolve_mcp_path`). Helpers already in the file: `is_absolute_request` and `path_components`. |
| `readonly_fs_server.py` | The read-only MCP server (stdio). Two tools: `list_dir` and `read_file`. Both are annotated `readOnlyHint=true`. There is no write tool. Uses `resolve_mcp_path` on every call. |
| `local_stdio.py` | The MCP client and the lecture demo CLI. Two TODOs: `connect_session` and `read_file`. |
| `NOTES.md` | The five-question matching quiz. |
| `test_mcp.py` | The test harness. 6 lecture checks and 12 exercise checks. |
| `data/mcp_sources/` | The server root: `ranger_probe_bulletin.md` and `travel_advisory.md`. |
| `data/users/alex/memories/citations.json` | Outside the MCP root, on purpose. The server must not list or read it. |

## Setup
Python 3.10+. Offline; no API key.
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
`requirements.txt` pins `mcp==2.3.0` and `pytest`. That is the official MCP Python SDK, current on 18 November 2026. The official Anthropic extra, when you later hook the same client up to Claude, is `pip install "anthropic[mcp]"` (Python 3.10+). Do not install `anthropic` for this lab, and do not export an API key.

Re-check the pin on the day you record. The MCP SDK is moving quickly; 2.x renamed `FastMCP` to `MCPServer` (`from mcp.server.mcpserver import MCPServer`). Client imports are still `ClientSession`, `StdioServerParameters`, and `stdio_client`.

## Run
```bash
python local_stdio.py demo
pytest test_mcp.py -v
```
Out of the box the 6 lecture checks pass and **all 12 exercise checks fail**. Those failures are the exercise. The starter leaves `resolve_mcp_path`, `connect_session`, and `read_file` unimplemented, so the demo will raise `NotImplementedError` until you finish them. Record the lecture demo from the **solution** folder, not this starter.

## Exercise
1. **`resolve_mcp_path(root, requested)`** in `mcp_paths.py`: return a resolved `Path` under the MCP root, or raise `PathRejected`. Reject `..` as any path component (even if it would stay inside). Reject absolute paths. After following symlinks, reject any location that is not under the root. Helpers already in the file: `is_absolute_request` and `path_components`.
2. **`connect_session(root)`** in `local_stdio.py`: build `StdioServerParameters` for `readonly_fs_server.py` with `--root`, open `stdio_client`, create a `ClientSession`, call `initialize()`, and yield the session.
3. **`read_file(session, path)`** in `local_stdio.py`: call `session.call_tool("read_file", {"path": path})` and pass the result through `_raise_if_rejected` so a refused path becomes `PathRejected`.

Done when `pytest test_mcp.py -v` shows all 18 tests passed. No network needed.

The full instructions are in the **U29 Exercise** sheet (the matching quiz). The answer guide and the solution zip are separate resources, so try the quiz first.

## Path rules
| Request | Outcome |
|---|---|
| `ranger_probe_bulletin.md` | Read. The text includes "Replace the dust cap after every logging run." |
| `.` (list the root) | `ranger_probe_bulletin.md` and `travel_advisory.md`. No `users/`, no Alex memories. |
| `../../users/alex/memories/citations.json` | Rejected: path traversal. Alex's file is not read. |
| `/etc/passwd` (or any absolute path) | Rejected: absolute path. The path is never opened. |
| `escape.md`, a symlink pointing outside the MCP root | Rejected: symlink escape. The outside file is not read. |
