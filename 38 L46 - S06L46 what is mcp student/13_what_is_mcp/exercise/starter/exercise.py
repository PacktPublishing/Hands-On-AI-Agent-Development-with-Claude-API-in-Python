"""Starter: bridge MCP to Claude tool use. Fill in each TODO, then run:  python ../evaluate.py starter"""


def to_claude_tools(mcp_tools):
    # TODO: [{"name", "description" (default ""), "input_schema" (from "inputSchema")}, ...]
    raise NotImplementedError


def to_tool_result(tool_use_id, mcp_result):
    # TODO: {"type": "tool_result", "tool_use_id": ..., "content": <text items joined by \n>, "is_error": ...}
    raise NotImplementedError


def pick_transport(config):
    # TODO: "command" -> "stdio"; "url" -> "streamable-http"; transport "sse" or anything else -> ValueError
    raise NotImplementedError


def who_controls(primitive):
    # TODO: tools -> "model", resources -> "application", prompts -> "user"; else ValueError
    raise NotImplementedError
