import time
import logging

import httpx


logger = logging.getLogger(__name__)


RETRYABLE_STATUS_CODES = {
    500,
    502,
    503,
    504
}


class AIServiceUnavailableError(RuntimeError):
    """Raised when the AI service remains unavailable."""


def is_retryable_error(error):

    status_code = getattr(error, "code", None)

    if status_code in RETRYABLE_STATUS_CODES:
        return True

    if isinstance(
        error,
        (
            httpx.ConnectError,
            httpx.TimeoutException,
            ConnectionError,
            TimeoutError
        )
    ):
        return True

    return False


def execute_with_retry(
    function,
    max_retries=3,
    initial_delay=2
):

    for attempt in range(max_retries + 1):

        try:

            return function()

        except Exception as error:

            if not is_retryable_error(error):
                raise

            if attempt == max_retries:

                raise AIServiceUnavailableError(
                    "The AI service is temporarily unavailable. "
                    "Please try again shortly."
                ) from error

            delay = initial_delay * (2 ** attempt)

            logger.warning(
                "Temporary AI failure: %s",
                type(error).__name__
            )

            print(
                f"[AGV AI] Temporary service failure. "
                f"Retrying in {delay} seconds "
                f"({attempt + 1}/{max_retries})..."
            )

            time.sleep(delay)
            