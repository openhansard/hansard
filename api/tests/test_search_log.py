import logging
import re

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, text
from sqlalchemy.pool import StaticPool

from database.engine import engine, search_engine
from middleware import request_log
from middleware.request_log import RequestLogMiddleware

_LOGGER_NAME = "middleware.request_log"
_SEARCH_WORD = "zebracrossing"
_SEARCH_LINE = re.compile(
    r"search endpoint=(?P<endpoint>\S+) status=(?P<status>\d+)"
    r" statements=(?P<statements>\d+) database_ms=[\d.]+ request_ms=[\d.]+"
    r" new_connections=(?P<new_connections>\d+)"
)


def _get_search_lines(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [
        record.getMessage()
        for record in caplog.records
        if record.getMessage().startswith("search ")
    ]


_scratch_engine = create_engine(
    "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
)
event.listen(
    _scratch_engine, "before_cursor_execute", request_log._start_statement_timer
)
event.listen(_scratch_engine, "after_cursor_execute", request_log._count_statement)
event.listen(_scratch_engine, "connect", request_log._count_new_connection)

_stub_api = FastAPI()
_stub_api.add_middleware(RequestLogMiddleware)
_stub_app = FastAPI()
_stub_app.mount("/api", _stub_api)


@_stub_api.get("/search/speeches")
def _search_speeches(q: str) -> dict[str, int]:
    with _scratch_engine.connect() as connection:
        connection.execute(text("SELECT 1"))
        connection.execute(text("SELECT 2"))
    return {}


@_stub_api.get("/people")
def _get_people() -> dict[str, int]:
    with _scratch_engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {}


def test_the_listeners_are_attached_to_both_engines() -> None:
    for attached_engine in (engine, search_engine):
        assert event.contains(
            attached_engine, "before_cursor_execute", request_log._start_statement_timer
        )
        assert event.contains(
            attached_engine, "after_cursor_execute", request_log._count_statement
        )
        assert event.contains(
            attached_engine, "connect", request_log._count_new_connection
        )


def test_the_logger_passes_the_search_line_without_test_log_capture() -> None:
    assert request_log.logger.isEnabledFor(logging.INFO)
    assert request_log.logger.handlers != []


def test_statements_run_in_a_worker_thread_are_counted_and_no_search_words_are_logged(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger=_LOGGER_NAME)
    client = TestClient(_stub_app)

    client.get("/api/search/speeches", params={"q": _SEARCH_WORD})
    client.get("/api/search/speeches", params={"q": _SEARCH_WORD})

    search_lines = _get_search_lines(caplog)
    assert len(search_lines) == 2
    for search_line in search_lines:
        match = _SEARCH_LINE.fullmatch(search_line)
        assert match is not None
        assert match["endpoint"] == "/search/speeches"
        assert match["statements"] == "2"
    first_match = _SEARCH_LINE.fullmatch(search_lines[0])
    second_match = _SEARCH_LINE.fullmatch(search_lines[1])
    assert first_match is not None
    assert second_match is not None
    assert first_match["new_connections"] == "1"
    assert second_match["new_connections"] == "0"
    assert _SEARCH_WORD not in caplog.text


def test_a_request_that_is_not_a_search_logs_no_search_line(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger=_LOGGER_NAME)
    client = TestClient(_stub_app)

    client.get("/api/people")

    assert _get_search_lines(caplog) == []


@pytest.mark.database
def test_a_search_on_the_real_engine_logs_its_statements_and_a_repeat_logs_none(
    api_client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO, logger=_LOGGER_NAME)

    api_client.get("/search/reports", params={"q": _SEARCH_WORD})
    api_client.get("/search/reports", params={"q": _SEARCH_WORD})

    first_line, second_line = _get_search_lines(caplog)
    first_match = _SEARCH_LINE.fullmatch(first_line)
    second_match = _SEARCH_LINE.fullmatch(second_line)
    assert first_match is not None
    assert second_match is not None
    assert first_match["endpoint"] == "/search/reports"
    assert int(first_match["statements"]) > 0
    assert second_match["statements"] == "0"
    assert _SEARCH_WORD not in caplog.text
