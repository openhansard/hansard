import json
import logging
from collections.abc import Callable, Generator
from contextlib import contextmanager
from datetime import date
from functools import partial
from typing import Annotated, Optional
from urllib.parse import urlsplit

from mcp.server.mcpserver import Context, MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.streamable_http_manager import StreamableHTTPASGIApp
from mcp.server.transport_security import TransportSecuritySettings
from mcp_types import ToolAnnotations
from pydantic import BaseModel, Field
from sqlmodel import Session

from database.engine import get_search_session, get_session
from enums import PersonReportFilter, ReportType, SearchSort
from exceptions.base import AppHttpExceptionBase
from middleware.mcp_request_context import (
    REQUEST_CONTEXT_SCOPE_KEY,
    McpRequestContextMiddleware,
)
from services import act as act_service
from services import person as person_service
from services import report as report_service
from services import search as search_service
from settings import settings
from utils.page_address import get_json_with_page_addresses
from utils.site_address import URL_SEPARATOR
from validators.request_limits import (
    EARLIEST_SEARCH_DATE,
    LATEST_SEARCH_DATE,
    MAX_ACT_SSO_CODE_LENGTH,
    MAX_CONSTITUENCY_LENGTH,
    MAX_INTEGER_COLUMN_VALUE,
    MAX_MINISTRY_SLUG_LENGTH,
    MAX_SEARCH_QUERY_LENGTH,
    NO_NUL_BYTE_PATTERN,
)
from validators.search import validate_can_search_reports, validate_can_search_speeches

MCP_PATH = "/mcp"
_DEFAULT_PAGE_SIZE = 20
_MAX_PAGE_SIZE = 100
_MAX_SPEECH_ANCHOR_LENGTH = 200
_MAX_REPORT_SLUG_LENGTH = 200
_LOCAL_HOSTS = ("127.0.0.1:*", "localhost:*", "[::1]:*")
_LOCAL_ORIGINS = ("http://127.0.0.1:*", "http://localhost:*", "http://[::1]:*")
_COMPACT_JSON_SEPARATORS = (",", ":")
_NO_HTTP_REQUEST_MESSAGE = "The tool was not called over HTTP."

_SERVER_INSTRUCTIONS = (
    "Singapore Parliament Hansard from Open Hansard (openhansard.sg), an unofficial site. "
    "Every tool reads one item at a time and returns the text as the record prints it. "
    "Quote the openhansard.sg addresses in the fields that end in _url when you cite a report, a paragraph, a person or an Act. "
    "The site counts only within one item. It does not compare parties, rank people by a count, "
    "or say how a member's views changed, so do not build that from these tools."
)
_RECORD_NOTE = (
    " The text is the record as printed. Every answer carries openhansard.sg addresses in fields that end in _url."
    " The site does not count, rank or compare people or parties, and says nothing about how a member's views changed."
)
_GET_ALL_ACTS_DESCRIPTION = (
    "List every Act the site holds, each with its SSO code and title." + _RECORD_NOTE
)
_GET_ACT_DESCRIPTION = (
    "One Act by its SSO code, such as AMA2017: its history entries and, for each, the Bill that made it "
    "with the reports that debated it, in the order the Bill went through Parliament."
    + _RECORD_NOTE
)
_GET_REPORT_DESCRIPTION = (
    "One report in full: a debate, an answer, a statement or a Bill reading, by its slug. "
    "It returns every paragraph with its speaker label as printed, the divisions, pictures and Bill links the report holds, "
    "and the previous and next report of its sitting. A long report can run to hundreds of kilobytes, "
    "so find the paragraph with search_speeches first when you need one passage."
    " Pass speech_ordinal and speech_anchor from a search result to check that a paragraph link still points at the same words."
    + _RECORD_NOTE
)
_SEARCH_SPEECHES_DESCRIPTION = (
    "Search paragraphs of the record. Words are matched after stemming. "
    "Quote a phrase, join alternatives with a capital OR, put a minus sign before a word to leave it out, "
    "and use connectors such as /3 for words within 3 of each other. "
    "Each result is one paragraph with a snippet, its report and its speaker label. "
    "At least one word or one filter is required. Results come a page at a time, "
    "and the total is a capped count of this one search." + _RECORD_NOTE
)
_SEARCH_REPORTS_DESCRIPTION = (
    "Search the titles of reports, with the same word rules as search_speeches. It does not search the text of a report, "
    "so a title with no match does not mean no report holds the words; use search_speeches for the text. "
    "Each result is one report. At least one word or one filter is required. "
    "Results come a page at a time." + _RECORD_NOTE
)
_GET_ALL_PERSONS_DESCRIPTION = (
    "List the people the record names, each with the spellings of their name, "
    "and the Parliaments, parties and constituencies of their terms, as printed. "
    "The filters narrow the list by one Parliament, party or constituency. The list is in name order, not ranked. "
    "With no filter it runs to about 600 kilobytes, so pass one when you can."
    + _RECORD_NOTE
)
_GET_PERSON_DESCRIPTION = (
    "One person by id, such as 255: the spellings of their name, each term with its party and constituency, "
    "and for each Parliament the counts of their own paragraphs, questions asked and sittings attended."
    + _RECORD_NOTE
)
_GET_PERSON_REPORTS_DESCRIPTION = (
    "The reports one person spoke in, newest first, a page at a time, each with the number of their paragraphs in it. "
    "Set report_filter to asked to list only the questions they asked." + _RECORD_NOTE
)

_READ_ONLY_ANNOTATIONS = ToolAnnotations(
    read_only_hint=True,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=False,
)

Page = Annotated[int, Field(ge=1, le=MAX_INTEGER_COLUMN_VALUE)]
SearchPage = Annotated[int, Field(ge=1, le=search_service.MAX_SEARCH_PAGE)]
PageSize = Annotated[int, Field(ge=1, le=_MAX_PAGE_SIZE)]
PersonId = Annotated[int, Field(ge=1, le=MAX_INTEGER_COLUMN_VALUE)]
ReportSlug = Annotated[str, Field(pattern=NO_NUL_BYTE_PATTERN)]
SearchQuery = Annotated[
    str, Field(max_length=MAX_SEARCH_QUERY_LENGTH, pattern=NO_NUL_BYTE_PATTERN)
]
ParliamentNumber = Annotated[int, Field(ge=0, le=MAX_INTEGER_COLUMN_VALUE)]
SearchDate = Annotated[date, Field(ge=EARLIEST_SEARCH_DATE, le=LATEST_SEARCH_DATE)]
MinistrySlug = Annotated[
    str,
    Field(
        min_length=1, max_length=MAX_MINISTRY_SLUG_LENGTH, pattern=NO_NUL_BYTE_PATTERN
    ),
]


def _get_transport_security() -> TransportSecuritySettings:
    if settings.site_url is None:
        return TransportSecuritySettings(
            allowed_hosts=list(_LOCAL_HOSTS), allowed_origins=list(_LOCAL_ORIGINS)
        )
    site_address = urlsplit(settings.site_url)
    return TransportSecuritySettings(
        allowed_hosts=[*_LOCAL_HOSTS, site_address.netloc],
        allowed_origins=[
            *_LOCAL_ORIGINS,
            f"{site_address.scheme}://{site_address.netloc}",
        ],
    )


def _get_site_origin() -> str:
    if settings.site_url is None:
        return ""
    return settings.site_url.rstrip(URL_SEPARATOR)


@contextmanager
def _raise_app_error_as_tool_error() -> Generator[None, None, None]:
    try:
        yield
    except AppHttpExceptionBase as error:
        raise ToolError(error.error_message) from error


def _get_tool_answer(
    get_response: Callable[[Session], BaseModel],
    get_session_to_use: Callable[[], Generator[Session, None, None]],
    ctx: Context,
) -> str:
    http_request = ctx.request_context.request
    if http_request is None:
        raise ToolError(_NO_HTTP_REQUEST_MESSAGE)
    request_context = http_request.scope[REQUEST_CONTEXT_SCOPE_KEY]
    with (
        _raise_app_error_as_tool_error(),
        contextmanager(get_session_to_use)() as session,
    ):
        response = request_context.copy().run(get_response, session)
    return json.dumps(
        get_json_with_page_addresses(
            response.model_dump(mode="json"), _get_site_origin(), None
        ),
        ensure_ascii=False,
        separators=_COMPACT_JSON_SEPARATORS,
    )


def _get_mcp_server() -> MCPServer:
    root_logger = logging.getLogger()
    handlers_to_restore = list(root_logger.handlers)
    level_to_restore = root_logger.level
    # NOTE: the constructor calls logging.basicConfig, which would put a Rich handler on the root logger and so reformat every line the platform logs; the root logger is put back as it was
    server = MCPServer(
        name="Open Hansard",
        instructions=_SERVER_INSTRUCTIONS,
        website_url=settings.site_url,
        log_level="WARNING",
    )
    root_logger.handlers[:] = handlers_to_restore
    root_logger.setLevel(level_to_restore)
    return server


mcp_server = _get_mcp_server()


@mcp_server.tool(
    description=_GET_ALL_ACTS_DESCRIPTION,
    annotations=_READ_ONLY_ANNOTATIONS,
    structured_output=False,
)
def get_all_acts(ctx: Context) -> str:
    return _get_tool_answer(act_service.get_all_acts, get_session, ctx)


@mcp_server.tool(
    description=_GET_ACT_DESCRIPTION,
    annotations=_READ_ONLY_ANNOTATIONS,
    structured_output=False,
)
def get_act(
    sso_code: Annotated[
        str, Field(max_length=MAX_ACT_SSO_CODE_LENGTH, pattern=NO_NUL_BYTE_PATTERN)
    ],
    ctx: Context,
) -> str:
    return _get_tool_answer(partial(act_service.get_act, sso_code), get_session, ctx)


@mcp_server.tool(
    description=_GET_REPORT_DESCRIPTION,
    annotations=_READ_ONLY_ANNOTATIONS,
    structured_output=False,
)
def get_report(
    report_slug: ReportSlug,
    ctx: Context,
    speech_ordinal: Annotated[Optional[int], Field(ge=0)] = None,
    speech_anchor: Annotated[
        Optional[str], Field(max_length=_MAX_SPEECH_ANCHOR_LENGTH)
    ] = None,
) -> str:
    return _get_tool_answer(
        partial(report_service.get_report, report_slug, speech_ordinal, speech_anchor),
        get_session,
        ctx,
    )


@mcp_server.tool(
    description=_SEARCH_SPEECHES_DESCRIPTION,
    annotations=_READ_ONLY_ANNOTATIONS,
    structured_output=False,
)
def search_speeches(
    ctx: Context,
    query: SearchQuery = "",
    parliament_number: Optional[ParliamentNumber] = None,
    date_from: Optional[SearchDate] = None,
    date_to: Optional[SearchDate] = None,
    report_type: Optional[ReportType] = None,
    person_id: Optional[PersonId] = None,
    constituency: Annotated[
        Optional[str],
        Field(
            min_length=1,
            max_length=MAX_CONSTITUENCY_LENGTH,
            pattern=NO_NUL_BYTE_PATTERN,
        ),
    ] = None,
    report_slug: Annotated[
        Optional[str],
        Field(max_length=_MAX_REPORT_SLUG_LENGTH, pattern=NO_NUL_BYTE_PATTERN),
    ] = None,
    act_sso_code: Annotated[
        Optional[str],
        Field(max_length=MAX_ACT_SSO_CODE_LENGTH, pattern=NO_NUL_BYTE_PATTERN),
    ] = None,
    ministry_slug: Optional[MinistrySlug] = None,
    sort: SearchSort = SearchSort.RELEVANCE,
    page: SearchPage = 1,
    page_size: PageSize = _DEFAULT_PAGE_SIZE,
    matches_per_report: Annotated[Optional[int], Field(ge=1, le=_MAX_PAGE_SIZE)] = None,
) -> str:
    with _raise_app_error_as_tool_error():
        validate_can_search_speeches(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            person_id,
            constituency,
            act_sso_code,
            ministry_slug,
        )
    return _get_tool_answer(
        partial(
            search_service.search_speeches,
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            person_id,
            constituency,
            report_slug,
            act_sso_code,
            ministry_slug,
            sort,
            page,
            page_size,
            matches_per_report,
        ),
        get_search_session,
        ctx,
    )


@mcp_server.tool(
    description=_SEARCH_REPORTS_DESCRIPTION,
    annotations=_READ_ONLY_ANNOTATIONS,
    structured_output=False,
)
def search_reports(
    ctx: Context,
    query: SearchQuery = "",
    parliament_number: Optional[ParliamentNumber] = None,
    date_from: Optional[SearchDate] = None,
    date_to: Optional[SearchDate] = None,
    report_type: Optional[ReportType] = None,
    is_text_available: Optional[bool] = None,
    ministry_slug: Optional[MinistrySlug] = None,
    sort: SearchSort = SearchSort.RELEVANCE,
    page: SearchPage = 1,
    page_size: PageSize = _DEFAULT_PAGE_SIZE,
) -> str:
    with _raise_app_error_as_tool_error():
        validate_can_search_reports(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            is_text_available,
            ministry_slug,
        )
    return _get_tool_answer(
        partial(
            search_service.search_reports,
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            is_text_available,
            ministry_slug,
            sort,
            page,
            page_size,
        ),
        get_search_session,
        ctx,
    )


@mcp_server.tool(
    description=_GET_ALL_PERSONS_DESCRIPTION,
    annotations=_READ_ONLY_ANNOTATIONS,
    structured_output=False,
)
def get_all_persons(
    ctx: Context,
    parliament_number: Optional[ParliamentNumber] = None,
    party: Annotated[
        Optional[str], Field(min_length=1, pattern=NO_NUL_BYTE_PATTERN)
    ] = None,
    constituency: Annotated[
        Optional[str], Field(min_length=1, pattern=NO_NUL_BYTE_PATTERN)
    ] = None,
) -> str:
    return _get_tool_answer(
        partial(person_service.get_all_persons, parliament_number, party, constituency),
        get_session,
        ctx,
    )


@mcp_server.tool(
    description=_GET_PERSON_DESCRIPTION,
    annotations=_READ_ONLY_ANNOTATIONS,
    structured_output=False,
)
def get_person(person_id: PersonId, ctx: Context) -> str:
    return _get_tool_answer(
        partial(person_service.get_person, person_id), get_session, ctx
    )


@mcp_server.tool(
    description=_GET_PERSON_REPORTS_DESCRIPTION,
    annotations=_READ_ONLY_ANNOTATIONS,
    structured_output=False,
)
def get_person_reports(
    person_id: PersonId,
    ctx: Context,
    page: Page = 1,
    page_size: PageSize = _DEFAULT_PAGE_SIZE,
    report_filter: Optional[PersonReportFilter] = None,
    report_type: Optional[ReportType] = None,
) -> str:
    return _get_tool_answer(
        partial(
            person_service.get_person_reports,
            person_id,
            page,
            page_size,
            report_filter,
            report_type,
        ),
        get_session,
        ctx,
    )


mcp_server.streamable_http_app(
    streamable_http_path=MCP_PATH,
    json_response=True,
    stateless_http=True,
    transport_security=_get_transport_security(),
)

mcp_endpoint = McpRequestContextMiddleware(
    StreamableHTTPASGIApp(mcp_server.session_manager)
)
