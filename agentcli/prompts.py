"""System prompt construction."""
from __future__ import annotations

from .tools import definitions_json


def build_system_prompt() -> str:
    """Assemble the system prompt, including the tool protocol and schema."""
    return (
        "You are a terminal assistant that can call tools to answer questions.\n\n"
        "On each turn, decide whether you can answer directly or need a tool.\n"
        "To call a tool, reply with ONLY a JSON object and nothing else:\n"
        '{"tool_name": "<name>", "parameters": { ... }}\n\n'
        "After a tool runs, you receive its output as a message beginning with "
        "'TOOL RESULT'. Use it to either call another tool or write the final "
        "answer. When you are done, reply in plain text (no JSON).\n\n"
        "Available tools:\n"
        f"{definitions_json()}\n\n"
        "Example:\n"
        '{"tool_name": "calculator", "parameters": {"expression": "12 * (3 + 4)"}}'
    )
