"""Anthropic messages adapter."""
from __future__ import annotations

import os
from typing import List

from . import LanguageModel, Message


class AnthropicProvider(LanguageModel):
    """Talks to the Anthropic Messages API.

    Same lazy-import contract as the OpenAI adapter: the SDK is only required at
    call time, not at import time.
    """

    def get_completion(self, system: str, messages: List[Message]) -> str:
        try:
            import anthropic
        except ImportError as exc:  # pragma: no cover - import guard
            raise RuntimeError(
                "anthropic package not installed. Run: pip install anthropic"
            ) from exc

        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError("ANTHROPIC_API_KEY is not set.")

        client = anthropic.Anthropic()
        resp = client.messages.create(
            model=self.model_name,
            system=system,
            messages=list(messages),
            max_tokens=1024,
            temperature=0,
        )
        return "".join(
            block.text for block in resp.content if block.type == "text"
        )
