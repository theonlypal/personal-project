"""Provider factory.

Model identifiers use the form ``<provider>/<model>``, for example
``openai/gpt-5.2`` or ``anthropic/claude-opus-4-6``.
"""
from __future__ import annotations

from . import LanguageModel
from .anthropic_provider import AnthropicProvider
from .openai_provider import OpenAIProvider

_PROVIDERS = {
    "openai": OpenAIProvider,
    "anthropic": AnthropicProvider,
}


def get_provider(model_identifier: str) -> LanguageModel:
    """Return the adapter for a ``provider/model`` identifier."""
    parts = model_identifier.split("/", 1)
    if len(parts) != 2 or not parts[0] or not parts[1]:
        raise ValueError(
            "Model identifier must be '<provider>/<model>', "
            "e.g. 'openai/gpt-5.2' or 'anthropic/claude-opus-4-6'."
        )

    provider_name, model_name = parts
    if provider_name not in _PROVIDERS:
        raise ValueError(
            f"Unknown provider '{provider_name}'. "
            f"Supported: {', '.join(sorted(_PROVIDERS))}."
        )
    return _PROVIDERS[provider_name](model_name=model_name)
