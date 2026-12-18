import pytest
import httpx

from llm.retry_handler import (
    execute_with_retry,
    is_retryable_error,
    AIServiceUnavailableError
)


class MockServerError(Exception):

    def __init__(self, code):

        self.code = code

        super().__init__(f"Mock error {code}")


def test_successful_request():

    result = execute_with_retry(
        lambda: "Success"
    )

    assert result == "Success"


@pytest.mark.parametrize(
    "code",
    [500, 502, 503, 504]
)
def test_retryable_server_errors(code):

    assert is_retryable_error(
        MockServerError(code)
    )


@pytest.mark.parametrize(
    "code",
    [400, 401, 403, 404, 429]
)
def test_non_retryable_errors(code):

    assert not is_retryable_error(
        MockServerError(code)
    )


def test_network_error():

    error = httpx.ConnectError(
        "Connection failed"
    )

    assert is_retryable_error(error)


def test_retry_then_success(monkeypatch):

    monkeypatch.setattr(
        "llm.retry_handler.time.sleep",
        lambda seconds: None
    )

    attempts = []

    def mock_request():

        attempts.append(1)

        if len(attempts) < 3:

            raise MockServerError(503)

        return "Recovered"

    result = execute_with_retry(mock_request)

    assert result == "Recovered"

    assert len(attempts) == 3


def test_retry_limit(monkeypatch):

    monkeypatch.setattr(
        "llm.retry_handler.time.sleep",
        lambda seconds: None
    )

    attempts = []

    def mock_request():

        attempts.append(1)

        raise MockServerError(503)

    with pytest.raises(AIServiceUnavailableError):

        execute_with_retry(mock_request)

    assert len(attempts) == 4


def test_exponential_backoff(monkeypatch):

    delays = []

    monkeypatch.setattr(
        "llm.retry_handler.time.sleep",
        lambda seconds: delays.append(seconds)
    )

    def mock_request():

        raise MockServerError(503)

    with pytest.raises(AIServiceUnavailableError):

        execute_with_retry(mock_request)

    assert delays == [2, 4, 8]


def test_non_retryable_error_propagates():

    attempts = []

    def mock_request():

        attempts.append(1)

        raise MockServerError(401)

    with pytest.raises(MockServerError):

        execute_with_retry(mock_request)

    assert len(attempts) == 1