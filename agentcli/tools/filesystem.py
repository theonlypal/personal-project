"""Read-only filesystem tools."""
from __future__ import annotations

import os

_MAX_CHARS = 8000


def read_file(path: str) -> str:
    """Return the text contents of a file, truncated to a safe length."""
    if not os.path.isfile(path):
        return f"ERROR: no such file: {path}"
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        data = handle.read(_MAX_CHARS + 1)
    if len(data) > _MAX_CHARS:
        return data[:_MAX_CHARS] + "\n... [truncated]"
    return data


def list_dir(path: str = ".") -> str:
    """Return a newline-separated listing of a directory."""
    if not os.path.isdir(path):
        return f"ERROR: no such directory: {path}"
    entries = sorted(os.listdir(path))
    if not entries:
        return "(empty)"
    lines = []
    for name in entries:
        full = os.path.join(path, name)
        lines.append(f"{name}/" if os.path.isdir(full) else name)
    return "\n".join(lines)
