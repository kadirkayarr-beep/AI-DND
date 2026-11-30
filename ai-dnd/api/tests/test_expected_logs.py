"""D-380 item 7: `expects_error_logs` drops exactly the expected lines, no more."""

import io
import logging
import unittest

from api.tests.expected_logs import API_LOGGER, expects_error_logs

LINE = "Campaign autosave failed"


class _Reaches(logging.Handler):
    """Collects what still reaches the handlers after the filter ran."""

    def __init__(self) -> None:
        super().__init__(logging.DEBUG)
        self.messages: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        """Store the formatted message of a record that was not absorbed."""
        self.messages.append(record.getMessage())


def _run(case_class: type[unittest.TestCase]) -> unittest.TestResult:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(case_class)
    return unittest.TextTestRunner(stream=io.StringIO()).run(suite)


class ExpectedLogsTests(unittest.TestCase):
    """The decorator absorbs only the stated lines, exactly counted, no setting kept."""

    def setUp(self) -> None:
        """Attach a handler to the API logger to tell absorbed from passed records."""
        self.logger = logging.getLogger(API_LOGGER)
        self.reaches = _Reaches()
        self.logger.addHandler(self.reaches)
        self.addCleanup(self.logger.removeHandler, self.reaches)
        # lines the tests pass on stay out of the output; only the handler sees them
        self.addCleanup(setattr, self.logger, "propagate", self.logger.propagate)
        self.logger.propagate = False

    def test_exact_count_passes_and_the_line_does_not_reach_the_output(self) -> None:
        """Two expected lines, two logged: passes, and neither is emitted."""

        class Case(unittest.TestCase):
            @expects_error_logs({LINE: 2})
            def test_it(self) -> None:
                """Log the expected line twice."""
                logging.getLogger(API_LOGGER).error("%s (error_type=%s)", LINE, "X")
                logging.getLogger(API_LOGGER).error("%s (error_type=%s)", LINE, "Y")

        if not _run(Case).wasSuccessful():
            self.fail("the exact count did not pass")
        if self.reaches.messages != []:
            self.fail(f"reached the output: {self.reaches.messages!r}")

    def test_a_missing_line_fails(self) -> None:
        """The save failure never logged: the test fails."""

        class Case(unittest.TestCase):
            @expects_error_logs({LINE: 1})
            def test_it(self) -> None:
                """Log nothing."""

        if len(_run(Case).failures) != 1:
            self.fail("expected exactly one failure")

    def test_a_second_line_fails(self) -> None:
        """A second autosave failure in a retry is not hidden."""

        class Case(unittest.TestCase):
            @expects_error_logs({LINE: 1})
            def test_it(self) -> None:
                """Log the expected line twice."""
                logging.getLogger(API_LOGGER).error(LINE)
                logging.getLogger(API_LOGGER).error(LINE)

        if len(_run(Case).failures) != 1:
            self.fail("expected exactly one failure")

    def test_every_other_line_still_reaches_the_output(self) -> None:
        """Other errors, a longer message and warnings are not absorbed."""

        class Case(unittest.TestCase):
            @expects_error_logs({LINE: 1})
            def test_it(self) -> None:
                """Log the expected line plus three others."""
                api = logging.getLogger(API_LOGGER)
                api.error(LINE)
                api.error("Engine turn failed")
                api.critical("%s and its receipt could not be reconciled", LINE)
                api.warning(LINE)

        if not _run(Case).wasSuccessful():
            self.fail("the test did not pass")
        expected = [
            "Engine turn failed",
            f"{LINE} and its receipt could not be reconciled",
            LINE,
        ]
        if self.reaches.messages != expected:
            self.fail(f"reached the output: {self.reaches.messages!r}")

    def test_logger_level_and_filters_are_restored(self) -> None:
        """No setting survives the test, a failing one included."""
        level, filters = self.logger.level, list(self.logger.filters)

        class Case(unittest.TestCase):
            @expects_error_logs({LINE: 1})
            def test_it(self) -> None:
                """Fail before logging."""
                self.fail("boom")

        if len(_run(Case).failures) != 1:
            self.fail("expected exactly one failure")
        after = (self.logger.level, list(self.logger.filters))
        if after != (level, filters):
            self.fail(f"logger settings changed: {after!r}")


class ExpectedLogsAsyncTests(unittest.IsolatedAsyncioTestCase):
    """The same decorator on a coroutine test."""

    @expects_error_logs({LINE: 1})
    async def test_an_async_test_is_awaited_and_checked(self) -> None:
        """Passes only if the awaited body logged the line once."""
        api = logging.getLogger(API_LOGGER)
        api.error("%s (error_type=%s)", LINE, "CampaignStorageError")


if __name__ == "__main__":
    unittest.main()
