"""LLM provider adapters.

Each provider exposes the same surface: ``get_completion(system, messages)``.
The transcript only ever uses the ``user`` and ``assistant`` roles so the same
message list works unchanged across OpenAI and Anthropic. The system prompt is
passed separately because Anthropic takes it as a top-level argument.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, List

Message = Dict[str, str]


class LanguageModel(ABC):
    """Common interface every provider adapter implements."""

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name

    @abstractmethod
    def get_completion(self, system: str, messages: List[Message]) -> str:
        """Return the model's text reply for the given system prompt + history."""
        raise NotImplementedError
