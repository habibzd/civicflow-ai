import pytest

from app import llm
from app.classification import ClassificationError


class FakeBlock:
    type = "text"

    def __init__(self, text):
        self.text = text


class FakeMessage:
    def __init__(self, text):
        self.content = [FakeBlock(text)]


def make_fake_client(reply=None, error=None):
    class FakeMessages:
        def create(self, **kwargs):
            if error is not None:
                raise error
            return FakeMessage(reply)

    class FakeClient:
        def __init__(self, **kwargs):
            self.messages = FakeMessages()

    return FakeClient


def test_returns_the_text_of_the_models_reply(monkeypatch):
    monkeypatch.setattr(llm.anthropic, "Anthropic", make_fake_client(reply='{"a": 1}'))
    assert llm.classify_with_llm("hello") == '{"a": 1}'


@pytest.mark.parametrize("error", [TimeoutError("slow"), RuntimeError("boom"), ConnectionError("down")])
def test_any_service_failure_becomes_a_classification_error(monkeypatch, error):
    monkeypatch.setattr(llm.anthropic, "Anthropic", make_fake_client(error=error))
    with pytest.raises(ClassificationError):
        llm.classify_with_llm("hello")


def test_missing_api_key_becomes_a_classification_error(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(ClassificationError):
        llm.classify_with_llm("hello")
