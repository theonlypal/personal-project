import pytest

from agentcli.providers.anthropic_provider import AnthropicProvider
from agentcli.providers.factory import get_provider
from agentcli.providers.openai_provider import OpenAIProvider


def test_openai_identifier():
    provider = get_provider("openai/gpt-5.2")
    assert isinstance(provider, OpenAIProvider)
    assert provider.model_name == "gpt-5.2"


def test_anthropic_identifier():
    provider = get_provider("anthropic/claude-opus-4-6")
    assert isinstance(provider, AnthropicProvider)
    assert provider.model_name == "claude-opus-4-6"


def test_model_name_with_slash_is_preserved():
    provider = get_provider("openai/org/custom-model")
    assert provider.model_name == "org/custom-model"


def test_bad_format_raises():
    with pytest.raises(ValueError):
        get_provider("gpt-5.2")


def test_unknown_provider_raises():
    with pytest.raises(ValueError):
        get_provider("cohere/command-r")
