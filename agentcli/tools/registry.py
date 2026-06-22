"""Tool registry: names -> callables, plus the schema the model is shown."""
from __future__ import annotations

import json
from typing import Any, Callable, Dict

from .calculator import calculate
from .filesystem import list_dir, read_file
from .http import http_get


def _calculator(expression: str) -> str:
    try:
        return str(calculate(expression))
    except Exception as exc:  # noqa: BLE001 - surface any parse/eval error to the model
        return f"ERROR: {exc}"


AVAILABLE_TOOLS: Dict[str, Callable[..., str]] = {
    "calculator": _calculator,
    "read_file": read_file,
    "list_dir": list_dir,
    "http_get": http_get,
}

TOOL_DEFINITIONS = [
    {
        "name": "calculator",
        "description": "Evaluate a basic arithmetic expression (+, -, *, /, //, %, **).",
        "parameters": {
            "expression": "string - the arithmetic expression to evaluate",
        },
    },
    {
        "name": "read_file",
        "description": "Read the text contents of a local file.",
        "parameters": {
            "path": "string - path to the file to read",
        },
    },
    {
        "name": "list_dir",
        "description": "List the entries of a local directory.",
        "parameters": {
            "path": "string - directory path, defaults to the current directory",
        },
    },
    {
        "name": "http_get",
        "description": "Perform an HTTP GET request and return the response body.",
        "parameters": {
            "url": "string - absolute http(s) URL to fetch",
        },
    },
]


def dispatch(name: str, parameters: Dict[str, Any]) -> str:
    """Run a registered tool, returning its result (or an error string)."""
    if name not in AVAILABLE_TOOLS:
        return f"ERROR: unknown tool: {name}"
    try:
        return AVAILABLE_TOOLS[name](**(parameters or {}))
    except TypeError as exc:
        return f"ERROR: bad parameters for {name}: {exc}"


def definitions_json() -> str:
    """Return the tool schema as a formatted JSON string for the prompt."""
    return json.dumps(TOOL_DEFINITIONS, indent=2)
