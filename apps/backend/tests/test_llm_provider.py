"""LLM provider protocol smoke tests."""

from app.providers.llm import Completion, Message
from app.providers.openrouter import OpenRouterProvider


def test_message_and_completion_models() -> None:
    msg = Message(role="user", content="hello")
    assert msg.role == "user"
    completion = Completion(content="hi", model="test")
    assert completion.usage == {}


def test_openrouter_provider_instantiates() -> None:
    provider = OpenRouterProvider()
    assert provider is not None
