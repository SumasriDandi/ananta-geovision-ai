from unittest.mock import Mock

import pytest

from llm.agent import GeoVisionAgent
from llm.retry_handler import AIServiceUnavailableError


@pytest.fixture
def agent():

    instance = GeoVisionAgent.__new__(GeoVisionAgent)
    instance.chat = Mock()

    return instance


def test_online_response(agent, monkeypatch):

    response = Mock()
    response.text = "Online analytical response"

    agent.chat.send_message.return_value = response

    offline = Mock()

    monkeypatch.setattr(
        "llm.agent.get_offline_response",
        offline
    )

    result = agent.ask("Water area")

    assert result == "Online analytical response"

    offline.assert_not_called()


def test_automatic_offline_fallback(agent, monkeypatch):

    def unavailable(*args, **kwargs):

        raise AIServiceUnavailableError(
            "Simulated service failure"
        )

    monkeypatch.setattr(
        "llm.agent.execute_with_retry",
        unavailable
    )

    result = agent.ask("Vegetation area")

    assert "Local analytical mode" in result
    assert "106.93 km²" in result


def test_offline_unsupported_question(agent, monkeypatch):

    def unavailable(*args, **kwargs):

        raise AIServiceUnavailableError(
            "Simulated service failure"
        )

    monkeypatch.setattr(
        "llm.agent.execute_with_retry",
        unavailable
    )

    result = agent.ask(
        "How many buildings are present?"
    )

    assert "not supported" in result


def test_missing_local_report(agent, monkeypatch):

    def unavailable(*args, **kwargs):

        raise AIServiceUnavailableError()

    def missing_report(question):

        raise FileNotFoundError()

    monkeypatch.setattr(
        "llm.agent.execute_with_retry",
        unavailable
    )

    monkeypatch.setattr(
        "llm.agent.get_offline_response",
        missing_report
    )

    result = agent.ask("Water area")

    assert "could not be found" in result


def test_empty_question(agent):

    result = agent.ask("   ")

    assert result == "Please enter a valid question."

    agent.chat.send_message.assert_not_called()


def test_invalid_report(agent, monkeypatch):

    def unavailable(*args, **kwargs):

        raise AIServiceUnavailableError()

    def invalid_report(question):

        raise ValueError("Invalid report")

    monkeypatch.setattr(
        "llm.agent.execute_with_retry",
        unavailable
    )

    monkeypatch.setattr(
        "llm.agent.get_offline_response",
        invalid_report
    )

    result = agent.ask("Water area")

    assert "could not be completed" in result


def test_permanent_error_propagates(agent, monkeypatch):

    def permanent_error(*args, **kwargs):

        raise ValueError("Permanent error")

    monkeypatch.setattr(
        "llm.agent.execute_with_retry",
        permanent_error
    )

    with pytest.raises(ValueError):

        agent.ask("Water area")