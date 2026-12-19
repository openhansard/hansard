import logging
import re
from contextvars import ContextVar
from dataclasses import dataclass
from time import perf_counter
from typing import Optional

from fastapi import status
from sqlalchemy import event
from sqlalchemy.engine import Connection
from sqlalchemy.engine.interfaces import DBAPIConnection, DBAPICursor, ExecutionContext
from sqlalchemy.pool import ConnectionPoolEntry
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from database.engine import engine, search_engine
from enums import SearchEndpoint

_SLOW_REQUEST_SECONDS = 3
_MILLISECONDS_PER_SECOND = 1_000
_HTTP_SCOPE_TYPE = "http"
_RESPONSE_START_TYPE = "http.response.start"
_QUERY_STRING_ENCODING = "latin-1"
_NO_ERROR = ""
_STATEMENT_STARTED_AT_KEY = "statement_started_at"
_REPORT_SLUG_PATTERN = "[^/]+"
_SEARCH_ENDPOINT_PATTERNS = tuple(
    (
        search_endpoint,
        re.compile(
            search_endpoint.value.replace("{report_slug}", _REPORT_SLUG_PATTERN)
        ),
    )
    for search_endpoint in SearchEndpoint
)

logger = logging.getLogger(__name__)
# NOTE: the root logger has no handler and passes WARNING and above only, so the per-search line at INFO needs this logger's own handler to reach the platform logs
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler())


@dataclass
class _SearchStatistics:
    statement_count: int = 0
    database_seconds: float = 0.0
    new_connection_count: int = 0


# NOTE: one object per search request; a sync endpoint runs in a worker thread that gets a copy of this context, so the thread and the middleware share the one object
_search_statistics: ContextVar[Optional[_SearchStatistics]] = ContextVar(
    "search_statistics", default=None
)


def _start_statement_timer(
    connection: Connection,
    cursor: DBAPICursor,
    statement: str,
    parameters: object,
    context: Optional[ExecutionContext],
    executemany: bool,
) -> None:
    connection.info[_STATEMENT_STARTED_AT_KEY] = perf_counter()


def _count_statement(
    connection: Connection,
    cursor: DBAPICursor,
    statement: str,
    parameters: object,
    context: Optional[ExecutionContext],
    executemany: bool,
) -> None:
    search_statistics = _search_statistics.get()
    if search_statistics is None:
        return
    search_statistics.statement_count += 1
    search_statistics.database_seconds += (
        perf_counter() - connection.info[_STATEMENT_STARTED_AT_KEY]
    )


def _count_new_connection(
    dbapi_connection: DBAPIConnection, connection_record: ConnectionPoolEntry
) -> None:
    search_statistics = _search_statistics.get()
    if search_statistics is not None:
        search_statistics.new_connection_count += 1


for _engine in (engine, search_engine):
    event.listen(_engine, "before_cursor_execute", _start_statement_timer)
    event.listen(_engine, "after_cursor_execute", _count_statement)
    event.listen(_engine, "connect", _count_new_connection)


def _get_search_endpoint(scope: Scope) -> Optional[SearchEndpoint]:
    route_path = scope["path"].removeprefix(scope.get("root_path", ""))
    for search_endpoint, path_pattern in _SEARCH_ENDPOINT_PATTERNS:
        if path_pattern.fullmatch(route_path) is not None:
            return search_endpoint
    return None


def _should_log_request(status_code: int, duration_seconds: float) -> bool:
    return (
        status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        or status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        or duration_seconds > _SLOW_REQUEST_SECONDS
    )


def _log_request(
    scope: Scope, status_code: int, duration_seconds: float, error_name: str
) -> None:
    route = scope.get("route")
    log_level = (
        logging.ERROR
        if status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        else logging.WARNING
    )
    logger.log(
        log_level,
        "request method=%s route=%s path_params=%s query=%s status=%s duration_ms=%d error=%s",
        scope["method"],
        route.path if route is not None else scope["path"],
        scope.get("path_params", {}),
        scope["query_string"].decode(_QUERY_STRING_ENCODING),
        status_code,
        duration_seconds * _MILLISECONDS_PER_SECOND,
        error_name,
    )


def _log_search(
    search_endpoint: SearchEndpoint,
    search_statistics: _SearchStatistics,
    status_code: int,
    duration_seconds: float,
) -> None:
    logger.info(
        "search endpoint=%s status=%s statements=%d database_ms=%.1f request_ms=%.1f new_connections=%d",
        search_endpoint.value,
        status_code,
        search_statistics.statement_count,
        search_statistics.database_seconds * _MILLISECONDS_PER_SECOND,
        duration_seconds * _MILLISECONDS_PER_SECOND,
        search_statistics.new_connection_count,
    )


class _StatusCapturingSend:
    def __init__(self, send: Send):
        self.send = send
        self.status_code: Optional[int] = None

    async def __call__(self, message: Message) -> None:
        if message["type"] == _RESPONSE_START_TYPE:
            self.status_code = message["status"]
        await self.send(message)


class RequestLogMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != _HTTP_SCOPE_TYPE:
            await self.app(scope, receive, send)
            return
        started_at = perf_counter()
        capturing_send = _StatusCapturingSend(send)
        search_endpoint = _get_search_endpoint(scope)
        search_statistics = _SearchStatistics()
        statistics_token = (
            _search_statistics.set(search_statistics)
            if search_endpoint is not None
            else None
        )
        try:
            await self.app(scope, receive, capturing_send)
        except Exception as error_to_record:
            _log_request(
                scope,
                status.HTTP_500_INTERNAL_SERVER_ERROR,
                perf_counter() - started_at,
                type(error_to_record).__name__,
            )
            raise
        finally:
            if statistics_token is not None:
                _search_statistics.reset(statistics_token)
        duration_seconds = perf_counter() - started_at
        if capturing_send.status_code is None:
            return
        if search_endpoint is not None:
            _log_search(
                search_endpoint,
                search_statistics,
                capturing_send.status_code,
                duration_seconds,
            )
        if _should_log_request(capturing_send.status_code, duration_seconds):
            _log_request(scope, capturing_send.status_code, duration_seconds, _NO_ERROR)
