"""The agentic loop: prompt -> optional tool call -> result -> repeat."""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import List, Optional

from .providers import LanguageModel, Message
from .tools import AVAILABLE_TOOLS, dispatch


@dataclass
class ToolCall:
    name: str
    parameters: dict


def parse_tool_call(text: str) -> Optional[ToolCall]:
    """Parse a model reply into a ToolCall, or None for a plain-text answer.

    Tolerates a ```json ... ``` fence around the object, which models add often
    enough to be worth handling.
    """
    candidate = text.strip()
    if candidate.startswith("```"):
        candidate = candidate.strip("`")
        if candidate.lstrip().lower().startswith("json"):
            candidate = candidate.lstrip()[4:]
        candidate = candidate.strip()

    try:
        obj = json.loads(candidate)
    except json.JSONDecodeError:
        return None
    if not isinstance(obj, dict):
        return None

    name = obj.get("tool_name")
    if name not in AVAILABLE_TOOLS:
        return None
    params = obj.get("parameters") or {}
    if not isinstance(params, dict):
        return None
    return ToolCall(name=name, parameters=params)


class Agent:
    """Runs a single user turn to completion, calling tools as needed."""

    def __init__(
        self,
        provider: LanguageModel,
        system: str,
        max_steps: int = 5,
        verbose: bool = True,
    ) -> None:
        self.provider = provider
        self.system = system
        self.max_steps = max_steps
        self.verbose = verbose
        self.history: List[Message] = []

    def _log(self, message: str) -> None:
        if self.verbose:
            print(message)

    def send(self, user_input: str) -> str:
        """Process one user message and return the final assistant reply."""
        self.history.append({"role": "user", "content": user_input})

        for _ in range(self.max_steps):
            reply = self.provider.get_completion(self.system, self.history)
            call = parse_tool_call(reply)
            if call is None:
                self.history.append({"role": "assistant", "content": reply})
                return reply

            self._log(f"[tool] {call.name}({call.parameters})")
            result = dispatch(call.name, call.parameters)
            self._log(f"[result] {result[:200]}")
            self.history.append({"role": "assistant", "content": reply})
            self.history.append(
                {"role": "user", "content": f"TOOL RESULT ({call.name}):\n{result}"}
            )

        # Step budget exhausted: force a plain-text answer.
        self.history.append(
            {
                "role": "user",
                "content": "Stop calling tools and give your final answer now.",
            }
        )
        final = self.provider.get_completion(self.system, self.history)
        self.history.append({"role": "assistant", "content": final})
        return final
