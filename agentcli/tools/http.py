"""Minimal HTTP GET tool built on the standard library."""
from __future__ import annotations

import urllib.error
import urllib.request

_MAX_CHARS = 4000
_TIMEOUT = 20


def http_get(url: str) -> str:
    """Fetch a URL and return its status line plus a slice of the body."""
    if not url.startswith(("http://", "https://")):
        return "ERROR: url must start with http:// or https://"
    req = urllib.request.Request(url, headers={"User-Agent": "agentcli/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            status = resp.getcode()
    except urllib.error.URLError as exc:
        return f"ERROR: request failed: {exc}"
    if len(body) > _MAX_CHARS:
        body = body[:_MAX_CHARS] + "\n... [truncated]"
    return f"HTTP {status}\n{body}"
