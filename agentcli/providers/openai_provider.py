"""OpenAI chat-completions adapter."""
from __future__ import annotations

import os
from typing import List

from . import LanguageModel, Message


class OpenAIProvider(LanguageModel):
    """Talks to the OpenAI Chat Completions API.

    The SDK is imported lazily inside ``get_completion`` so the rest of the
    package (and the test suite) can import this module without the dependency
    installed or an API key present.
    """

    def get_completion(self, system: str, messages: List[Message]) -> str:
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover - import guard
            raise RuntimeError(
                "openai package not installed. Run: pip install openai"
            ) from exc

        if not os.environ.get("OPENAI_API_KEY"):
            raise RuntimeError("OPENAI_API_KEY is not set.")

        client = OpenAI()
        payload = [{"role": "system", "content": system}] + list(messages)
        resp = client.chat.completions.create(
            model=self.model_name,
            messages=payload,
            temperature=0,
        )
        return resp.choices[0].message.content or ""
