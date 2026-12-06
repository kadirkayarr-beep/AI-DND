"""Expected error-log lines for tests whose subject is a failed save (D-380 item 7).

A test that injects a save failure makes the API log that failure as an
error. `expects_error_logs` takes exactly those lines out of the test output
and fails the test unless each expected line was logged exactly the stated
number of times. Nothing else changes: the logger level and propagation stay
as they are, so any other warning or error (a second save failure, an engine
failure in a retry) still reaches the output, and a missing or extra expected
line fails the test.
"""

import contextlib
import functools
import inspect
import logging
from collections import Counter
from collections.abc import Callable, Iterator
from typing import Any

API_LOGGER = "ai_dnd.api"
_DETAIL_START = " (error_type="


class _Absorb(logging.Filter):
    """Counts and drops the expected error records; lets every other record pass."""

    def __init__(self, expected: dict[str, int]) -> None:
        super().__init__()
        self.expected = expected
        self.seen: Counter[str] = Counter()

    def filter(self, record: logging.LogRecord) -> bool:
        """Return False for an expected ERROR or CRITICAL line (counted), else True."""
        if record.levelno < logging.ERROR:
            return True
        text = record.getMessage().split(_DETAIL_START)[0]
        if text in self.expected:
            self.seen[text] += 1
            return False
        return True


@contextlib.contextmanager
def _absorbing(expected: dict[str, int]) -> Iterator[None]:
    absorb = _Absorb(expected)
    logger = logging.getLogger(API_LOGGER)
    logger.addFilter(absorb)
    try:
        yield
    finally:
        logger.removeFilter(absorb)
    if absorb.seen != Counter(expected):
        message = f"expected error log lines {expected}, saw {dict(absorb.seen)}"
        raise AssertionError(message)


def expects_error_logs(
    expected: dict[str, int],
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Decorate a test method (sync or async) with its exact expected error lines."""

    def decorate(method: Callable[..., Any]) -> Callable[..., Any]:
        if inspect.iscoroutinefunction(method):

            @functools.wraps(method)
            async def run_async(*args: object, **kwargs: object) -> object:
                with _absorbing(expected):
                    return await method(*args, **kwargs)

            return run_async

        @functools.wraps(method)
        def run(*args: object, **kwargs: object) -> object:
            with _absorbing(expected):
                return method(*args, **kwargs)

        return run

    return decorate
