import json
import logging
from collections.abc import Callable, Generator
from contextlib import contextmanager
from datetime import date
from functools import partial
from typing import Annotated, Any, Optional
from urllib.parse import urlsplit

from mcp.server.mcpserver import Context, MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.streamable_http_manager import StreamableHTTPASGIApp
from mcp.server.transport_security import TransportSecuritySettings
from mcp_types import CallToolResult, InputRequiredResult, ToolAnnotations
from mcp_types import Tool as ListedTool
from pydantic import BaseModel, Field, WithJsonSchema
from sqlmodel import Session

from database.engine import get_search_session, get_session, hold_connection_slot
from enums import PersonReportFilter, ReportType, SearchReportType, SearchSort
from exceptions.base import AppHttpExceptionBase
from middleware.mcp_request_context import (
    REQUEST_CONTEXT_SCOPE_KEY,
    McpRequestContextMiddleware,
)
from schemas.mcp import GetPersonListResponse, GetReportPageResponse, PersonListData
from schemas.person import GetAllPersonsResponse, PersonData
from services import act as act_service
from services import parliament as parliament_service
from services import person as person_service
from services import report as report_service
from services import search as search_service
from settings import settings
from utils.page_address import get_json_with_page_addresses, get_person_path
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
from validators.search import (
    validate_can_search_date_range,
    validate_can_search_report_matches,
    validate_can_search_reports,
    validate_can_search_speeches,
)

MCP_PATH = "/mcp"
_DEFAULT_PAGE_SIZE = 20
_MAX_PAGE_SIZE = 100
_MAX_SPEECH_ANCHOR_LENGTH = 200
_MAX_REPORT_SLUG_LENGTH = 200
_DEFAULT_PARAGRAPH_COUNT = 40
_MAX_PARAGRAPH_COUNT = 50
_BEFORE_FIRST_PARAGRAPH_ORDINAL = 0
_MAX_PERSON_NAME_LENGTH = 200
_LOCAL_HOSTS = ("127.0.0.1:*", "localhost:*", "[::1]:*")
_LOCAL_ORIGINS = ("http://127.0.0.1:*", "http://localhost:*", "http://[::1]:*")
_COMPACT_JSON_SEPARATORS = (",", ":")
_NO_HTTP_REQUEST_MESSAGE = "The tool was not called over HTTP."

_SERVER_INSTRUCTIONS = (
    "Singapore Parliament Hansard from Open Hansard (openhansard.sg). Not an official Parliament site. "
    "Each tool returns one kind of item: a report, a list of reports, paragraphs, a person or an Act, with the text as the record prints it. "
    "report_url, paragraph_url, person_url and act_url hold openhansard.sg addresses of a report, a paragraph, a person or an Act. "
    "Other fields that end in _url, such as official_record_url, point to the source on another site. "
    "The site counts only within one item. It holds no comparison of parties, no ranking of people by a count "
    "and no account of how a member's views changed."
)
_RECORD_NOTE = (
    " The text is the record as printed. report_url, paragraph_url, person_url and act_url hold openhansard.sg addresses;"
    " other _url fields point to the source on another site."
    " Counts are within one item; the data holds no comparison or ranking of people or parties"
    " and nothing on how a member's views changed."
)
_GET_ALL_ACTS_DESCRIPTION = (
    "Lists every Act the site holds, each with its SSO code, title and repeal_status: null for an Act in force, "
    "or the status SSO prints for an Act no longer in force, such as Repealed or Expired."
    + _RECORD_NOTE
)
_GET_ACT_DESCRIPTION = (
    "Returns one Act by its SSO code, such as AMA2017: its history entries and, for each, the Bill that made it "
    "with the reports that debated it, in the order the Bill went through Parliament. "
    "repeal_status is null for an Act in force. For an Act no longer in force it is the status SSO prints, "
    "such as Repealed or Expired, and repeal_date is the date SSO gives for it (null for an Act in force). "
    "Such an Act with no history entries lists under bills, newest first, "
    "the passed Bills matched to it by title and dates. "
    "A Bill that lapsed when a session ended and came back as a new Bill that passed is listed under that "
    "Bill's lapsed_bills, with its own reports." + _RECORD_NOTE
)
_GET_REPORT_DESCRIPTION = (
    "Returns one report by its slug: a debate, an answer, a statement or a Bill reading. "
    "It holds the paragraphs with their speaker labels as printed, the recorded votes, pictures and Bill links, "
    "and the previous and next report of its sitting. "
    "For a Bill reading, bill also names the Bill that lapsed before it (lapsed_bills) or, on a lapsed Bill's "
    "report, the Bill that passed in its place (passed_bill). A long report runs to hundreds of kilobytes, "
    "so the paragraphs come a page at a time: first_ordinal is the ordinal to start at (ordinals count up from 1) "
    "and paragraph_count the number of paragraphs, 40 by default and 50 at most. "
    "paragraph_total is the report's whole paragraph count and next_first_ordinal is where the next page starts, null on the last page. "
    "Pictures and recorded votes are those printed after a paragraph on the page. "
    "With speech_ordinal and speech_anchor from a search result, speech_link says whether that paragraph link "
    "still points at the same words; the check covers the whole report, whichever page is returned."
    + _RECORD_NOTE
)
_SEARCH_SPEECHES_DESCRIPTION = (
    "Searches the paragraphs of the record. "
    "Use it to find the exact paragraph where something was said; use search_report_matches to find whole reports on a topic, "
    "and search_reports to search titles only. "
    "Words are matched after stemming. "
    "For unquoted words, search adds common spelling and hyphen variants from a partial list unless a query uses a distance connector or has many alternatives or many two-word spellings. "
    "The added_forms field shows what was added. British spelling is still safer, except for -ise and -ize. "
    "The record mixes both forms, so join them with OR (minimise OR minimize). "
    "A quoted phrase matches as written, a capital OR joins alternatives, a minus sign before a word leaves it out, "
    "and a connector such as /3 matches words within 3 of each other. "
    "Each result is one paragraph with a snippet, its report and its speaker label. "
    "At least one word or one filter is required. Results come a page at a time, "
    "and the total is a capped count of this one search." + _RECORD_NOTE
)
_SEARCH_REPORTS_DESCRIPTION = (
    "Searches the titles of reports, with the same word rules as search_speeches. It holds titles only, not the text of a report, "
    "so a title with no match does not mean no report holds the words. "
    "Use it to find a report by its title; to search the text, use search_report_matches or search_speeches. "
    "Each result is one report. At least one word or one filter is required. "
    "With no words and date_from equal to date_to, it lists the reports of the sitting on that date. "
    "Results come a page at a time." + _RECORD_NOTE
)
_SEARCH_REPORT_MATCHES_DESCRIPTION = (
    "Searches report text and titles for most of the search words, with the same word rules as search_speeches. "
    "Use it to find whole reports on a topic; use search_speeches to find the exact paragraph where something was said, "
    "and search_reports to search titles only. "
    "Words can occur in different paragraphs. "
    "Quoted phrases, hyphenated words, wildcards, and conditions joined by connectors are checked within one paragraph or the title. "
    "Words joined by a typed AND must all be found. A minus sign or NOT before a word leaves out every report that holds it. "
    "At least one word or one filter is required. With no words, it lists every report the filters keep. "
    "By default, reports are ordered by a score that gives titles more weight, accounts for length, and grows with the share of the search words a report holds. "
    "With person_id, only that person's own paragraphs count towards a match, taken together within each report. "
    "Each result is one report with speech_ordinal identifying the paragraph holding the most of the found words, "
    "speaker_label its speaker label and speech_snippet a sentence of it. "
    "speech_ordinal is null, and the other two empty, when no words were given or when only the title holds the found words. "
    "Results come a page at a time, and the total is a capped count; a quoted phrase alone found in many paragraphs, or a search that leaves out a quoted phrase holding a common word such as 'the', stops at the first hundred at or above the page's last result."
    + _RECORD_NOTE
)
_GET_ALL_PERSONS_DESCRIPTION = (
    "Lists the people the record names, in name order, not ranked. Each row has the person's id, name, "
    "openhansard.sg address, the other spellings and printed names, and the first and last year of their terms. "
    "The name parameter keeps the people whose name, other spelling or printed name holds those letters, ignoring case. "
    "The Parliament, party and constituency parameters narrow the list by one Parliament, party or constituency. "
    "Each term, with its party and constituency, is in get_person." + _RECORD_NOTE
)
_GET_PERSON_DESCRIPTION = (
    "Returns one person by id, such as 255: the spellings of their name, each term with its party and constituency, "
    "and for each Parliament the counts of their own paragraphs, questions asked and sittings attended."
    + _RECORD_NOTE
)
_GET_PERSON_REPORTS_DESCRIPTION = (
    "Lists the reports one person spoke in, newest first, a page at a time, each with the number of their own paragraphs in it. "
    "With report_filter set to asked, it lists only the questions they asked. "
    "total_count counts all of the person's reports whatever the filter, and questions_asked_count counts the questions they asked."
    + _RECORD_NOTE
)

_GET_ALL_ACTS_TITLE = "List Acts"
_GET_ACT_TITLE = "Get an Act"
_GET_REPORT_TITLE = "Get a report"
_SEARCH_SPEECHES_TITLE = "Search speeches"
_SEARCH_REPORTS_TITLE = "Search reports"
_SEARCH_REPORT_MATCHES_TITLE = "Search whole reports"
_GET_ALL_PERSONS_TITLE = "List people"
_GET_PERSON_TITLE = "Get a person"
_GET_PERSON_REPORTS_TITLE = "List a person's reports"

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
# NOTE: the enum is written inline, because its $ref alone carries no type and a client that does not follow $ref would see an untyped parameter
SearchSortParameter = Annotated[
    SearchSort,
    WithJsonSchema(
        {"type": "string", "enum": [search_sort.value for search_sort in SearchSort]}
    ),
]
QueryParameter = Annotated[
    SearchQuery,
    Field(
        description="Words to search for, with the rules in this tool's description. Leave empty to list by filters alone."
    ),
]
ParliamentNumberParameter = Annotated[
    Optional[ParliamentNumber],
    Field(
        description="The number of one Parliament, such as 14. 0 is the Legislative Assembly, 1955 to 1965."
    ),
]
DateFromParameter = Annotated[
    Optional[SearchDate],
    Field(
        description="The earliest sitting date to keep, as YYYY-MM-DD. The day itself is kept."
    ),
]
DateToParameter = Annotated[
    Optional[SearchDate],
    Field(
        description="The latest sitting date to keep, as YYYY-MM-DD. The day itself is kept."
    ),
]
ReportTypeParameter = Annotated[
    Optional[ReportType],
    Field(
        description="Keeps one kind of report. written-answer-na is a written answer to a question put down for oral answer, matter-adj is an adjournment motion and atbp is assent to Bills passed."
    ),
]
SearchReportTypeParameter = Annotated[
    Optional[SearchReportType],
    Field(
        description="Keeps one kind of report, or one group of kinds: question for oral answers, written answers and written answers to oral questions, bills-and-budget for Bills, Bill introductions, assents to Bills passed and the Budget, statement for every kind of statement, clarification and personal explanation, or proceeding for the rest. written-answer-na is a written answer to a question put down for oral answer, matter-adj is an adjournment motion and atbp is assent to Bills passed."
    ),
]
PersonFilterParameter = Annotated[
    Optional[PersonId],
    Field(
        description="Keeps what one person said. The id is person_id in get_all_persons."
    ),
]
PersonIdParameter = Annotated[
    PersonId,
    Field(description="The person's id from get_all_persons."),
]
ActFilterParameter = Annotated[
    Optional[
        Annotated[
            str,
            Field(max_length=MAX_ACT_SSO_CODE_LENGTH, pattern=NO_NUL_BYTE_PATTERN),
        ]
    ],
    Field(
        description="Keeps the reports that debated the Bills behind one Act. The value is an SSO code from get_all_acts, such as AMA2017."
    ),
]
MinistryFilterParameter = Annotated[
    Optional[MinistrySlug],
    Field(
        description="Keeps the reports put to one ministry. The slug is the ministry's name in lower case with apostrophes dropped and hyphens between words, such as finance or prime-ministers-office. Matches questions put to that ministry, or its Budget debates when report_type is budget or bills-and-budget. Any other report_type that is not a question matches nothing."
    ),
]
AskedByFilterParameter = Annotated[
    Optional[PersonId],
    Field(
        description="Keeps the question reports one person asked, with every paragraph in them, the answer included. Add person_id to keep only that person's own paragraphs. The id is person_id in get_all_persons."
    ),
]
SortParameter = Annotated[
    SearchSortParameter,
    Field(
        description="The order of results. relevance is best match first, date is newest first and oldest is oldest first."
    ),
]
SearchPageParameter = Annotated[
    SearchPage,
    Field(description="The page of results, counting from 1."),
]
PageSizeParameter = Annotated[
    PageSize,
    Field(description="The number of results on one page."),
]


def _get_read_only_annotations(title: str) -> ToolAnnotations:
    return ToolAnnotations(
        title=title,
        read_only_hint=True,
        destructive_hint=False,
        idempotent_hint=True,
        open_world_hint=False,
    )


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


def _validate_parameters_are_known(tool: ListedTool, arguments: dict[str, Any]) -> None:
    parameter_names = list(tool.input_schema["properties"])
    unknown_names = [name for name in arguments if name not in parameter_names]
    if not unknown_names:
        return
    raise ToolError(
        f"Unknown parameter: {', '.join(unknown_names)}. "
        f"{tool.name} takes {', '.join(parameter_names) or 'no parameters'}."
    )


# NOTE: the SDK's argument model drops a name it does not know, so a misspelt filter would answer as if no filter were set
class _KnownParameterMcpServer(MCPServer):
    async def call_tool(
        self,
        name: str,
        arguments: dict[str, Any],
        context: Optional[Context] = None,
    ) -> CallToolResult | InputRequiredResult:
        for tool in await self.list_tools():
            if tool.name == name:
                _validate_parameters_are_known(tool, arguments)
        # NOTE: held for the tool call only, never for the whole request, because a client can keep an MCP request open for minutes (240 seconds on 1 January 2027), and eight of those would hold every slot
        async with hold_connection_slot():
            return await super().call_tool(name, arguments, context)


def _get_response_for_stored_filters(
    get_response: Callable[[Session], BaseModel],
    parliament_number: Optional[int],
    person_id: Optional[int],
    session: Session,
) -> BaseModel:
    if parliament_number is not None:
        parliament_service.validate_parliament_exists(parliament_number, session)
    if person_id is not None:
        person_service.validate_person_exists(person_id, session)
    return get_response(session)


def _is_placed_on_page(
    follows_ordinal: Optional[int],
    page_ordinals: set[int],
    report_ordinals: set[int],
    is_first_page: bool,
    is_last_page: bool,
) -> bool:
    if follows_ordinal in page_ordinals:
        return True
    if follows_ordinal == _BEFORE_FIRST_PARAGRAPH_ORDINAL:
        return is_first_page
    if follows_ordinal not in report_ordinals:
        return is_last_page
    return False


def _get_report_page(
    report_slug: str,
    speech_ordinal: Optional[int],
    speech_anchor: Optional[str],
    first_ordinal: int,
    paragraph_count: int,
    session: Session,
) -> GetReportPageResponse:
    report = report_service.get_report(
        report_slug, speech_ordinal, speech_anchor, session
    )
    later_speeches = [
        speech for speech in report.speeches if speech.ordinal >= first_ordinal
    ]
    page_speeches = later_speeches[:paragraph_count]
    next_speeches = later_speeches[paragraph_count:]
    page_ordinals = {speech.ordinal for speech in page_speeches}
    report_ordinals = {speech.ordinal for speech in report.speeches}
    is_first_page = len(later_speeches) == len(report.speeches)
    is_last_page = len(next_speeches) == 0
    return GetReportPageResponse(
        **{
            **dict(report),
            "speeches": page_speeches,
            "pictures": [
                picture
                for picture in report.pictures
                if _is_placed_on_page(
                    picture.follows_ordinal,
                    page_ordinals,
                    report_ordinals,
                    is_first_page,
                    is_last_page,
                )
            ],
            "division_notes": [
                division_note
                for division_note in report.division_notes
                if _is_placed_on_page(
                    division_note.count_line_ordinal,
                    page_ordinals,
                    report_ordinals,
                    is_first_page,
                    is_last_page,
                )
            ],
            "divisions": [
                division
                for division in report.divisions
                if _is_placed_on_page(
                    division.count_line_ordinal,
                    page_ordinals,
                    report_ordinals,
                    is_first_page,
                    is_last_page,
                )
            ],
            "divisions_without_names": [
                division
                for division in report.divisions_without_names
                if _is_placed_on_page(
                    division.count_line_ordinal,
                    page_ordinals,
                    report_ordinals,
                    is_first_page,
                    is_last_page,
                )
            ],
            "paragraph_total": len(report.speeches),
            "next_first_ordinal": None if is_last_page else next_speeches[0].ordinal,
        }
    )


def _is_person_named(person: PersonData, name: str) -> bool:
    folded_name = name.casefold()
    return any(
        folded_name in printed_name.casefold()
        for printed_name in (
            person.canonical_name,
            *person.name_variants,
            *(name_spelling.spelling for name_spelling in person.name_spellings),
        )
    )


def _get_person_list_data(person: PersonData) -> PersonListData:
    first_years = [
        membership.first_sitting_date.year
        for membership in person.memberships
        if membership.first_sitting_date is not None
    ]
    last_years = [
        membership.last_sitting_date.year
        for membership in person.memberships
        if membership.last_sitting_date is not None
    ]
    return PersonListData(
        person_id=person.person_id,
        canonical_name=person.canonical_name,
        name_variants=person.name_variants,
        name_spellings=[
            name_spelling.spelling for name_spelling in person.name_spellings
        ],
        person_url=f"{_get_site_origin()}{get_person_path(person.person_id, person.person_slug)}",
        first_year=min(first_years, default=None),
        last_year=max(last_years, default=None),
    )


def _get_person_list(
    name: Optional[str],
    parliament_number: Optional[int],
    party: Optional[str],
    constituency: Optional[str],
    session: Session,
) -> GetPersonListResponse:
    if parliament_number is not None:
        parliament_service.validate_parliament_exists(parliament_number, session)
    person_service.validate_person_filters_exist(party, constituency, session)
    all_persons: GetAllPersonsResponse = person_service.get_all_persons(
        parliament_number, party, constituency, session
    )
    return GetPersonListResponse(
        persons=[
            _get_person_list_data(person)
            for person in all_persons.persons
            if name is None or _is_person_named(person, name)
        ]
    )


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
    server = _KnownParameterMcpServer(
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
    title=_GET_ALL_ACTS_TITLE,
    description=_GET_ALL_ACTS_DESCRIPTION,
    annotations=_get_read_only_annotations(_GET_ALL_ACTS_TITLE),
    structured_output=False,
)
def get_all_acts(ctx: Context) -> str:
    return _get_tool_answer(act_service.get_all_acts, get_session, ctx)


@mcp_server.tool(
    title=_GET_ACT_TITLE,
    description=_GET_ACT_DESCRIPTION,
    annotations=_get_read_only_annotations(_GET_ACT_TITLE),
    structured_output=False,
)
def get_act(
    sso_code: Annotated[
        str,
        Field(
            max_length=MAX_ACT_SSO_CODE_LENGTH,
            pattern=NO_NUL_BYTE_PATTERN,
            description="The Act's SSO code from get_all_acts, such as AMA2017.",
        ),
    ],
    ctx: Context,
) -> str:
    return _get_tool_answer(partial(act_service.get_act, sso_code), get_session, ctx)


@mcp_server.tool(
    title=_GET_REPORT_TITLE,
    description=_GET_REPORT_DESCRIPTION,
    annotations=_get_read_only_annotations(_GET_REPORT_TITLE),
    structured_output=False,
)
def get_report(
    report_slug: Annotated[
        ReportSlug,
        Field(
            description="The report's report_slug from a search result or a list of reports."
        ),
    ],
    ctx: Context,
    speech_ordinal: Annotated[
        Optional[int],
        Field(
            ge=0,
            description="The ordinal of a paragraph from search_speeches. Give it with speech_anchor to check a link to that paragraph.",
        ),
    ] = None,
    speech_anchor: Annotated[
        Optional[str],
        Field(
            max_length=_MAX_SPEECH_ANCHOR_LENGTH,
            description="The anchor of a paragraph from search_speeches. Give it with speech_ordinal.",
        ),
    ] = None,
    first_ordinal: Annotated[
        int,
        Field(
            ge=0,
            le=MAX_INTEGER_COLUMN_VALUE,
            description="The paragraph ordinal to start at. Pass next_first_ordinal to get the next page.",
        ),
    ] = 0,
    paragraph_count: Annotated[
        int,
        Field(
            ge=1,
            le=_MAX_PARAGRAPH_COUNT,
            description="The number of paragraphs to return.",
        ),
    ] = _DEFAULT_PARAGRAPH_COUNT,
) -> str:
    return _get_tool_answer(
        partial(
            _get_report_page,
            report_slug,
            speech_ordinal,
            speech_anchor,
            first_ordinal,
            paragraph_count,
        ),
        get_session,
        ctx,
    )


@mcp_server.tool(
    title=_SEARCH_SPEECHES_TITLE,
    description=_SEARCH_SPEECHES_DESCRIPTION,
    annotations=_get_read_only_annotations(_SEARCH_SPEECHES_TITLE),
    structured_output=False,
)
def search_speeches(
    ctx: Context,
    query: QueryParameter = "",
    parliament_number: ParliamentNumberParameter = None,
    date_from: DateFromParameter = None,
    date_to: DateToParameter = None,
    report_type: SearchReportTypeParameter = None,
    person_id: PersonFilterParameter = None,
    constituency: Annotated[
        Optional[str],
        Field(
            min_length=1,
            max_length=MAX_CONSTITUENCY_LENGTH,
            pattern=NO_NUL_BYTE_PATTERN,
            description="Keeps what the members for one constituency said, without lines from the chair. Give the whole name, such as Ang Mo Kio.",
        ),
    ] = None,
    report_slug: Annotated[
        Optional[str],
        Field(
            max_length=_MAX_REPORT_SLUG_LENGTH,
            pattern=NO_NUL_BYTE_PATTERN,
            description="Searches within one report. The value is a report_slug from a search result.",
        ),
    ] = None,
    act_sso_code: ActFilterParameter = None,
    ministry_slug: MinistryFilterParameter = None,
    asked_by_person_id: AskedByFilterParameter = None,
    sort: SortParameter = SearchSort.RELEVANCE,
    page: SearchPageParameter = 1,
    page_size: PageSizeParameter = _DEFAULT_PAGE_SIZE,
    matches_per_report: Annotated[
        Optional[int],
        Field(
            ge=1,
            le=_MAX_PAGE_SIZE,
            description="Groups the results by report, with up to this many paragraphs from each. page_size then counts reports.",
        ),
    ] = None,
) -> str:
    with _raise_app_error_as_tool_error():
        validate_can_search_date_range(date_from, date_to)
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
            asked_by_person_id,
        )
    return _get_tool_answer(
        partial(
            _get_response_for_stored_filters,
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
                asked_by_person_id,
                sort,
                page,
                page_size,
                matches_per_report,
            ),
            parliament_number,
            person_id,
        ),
        get_search_session,
        ctx,
    )


@mcp_server.tool(
    title=_SEARCH_REPORTS_TITLE,
    description=_SEARCH_REPORTS_DESCRIPTION,
    annotations=_get_read_only_annotations(_SEARCH_REPORTS_TITLE),
    structured_output=False,
)
def search_reports(
    ctx: Context,
    query: QueryParameter = "",
    parliament_number: ParliamentNumberParameter = None,
    date_from: DateFromParameter = None,
    date_to: DateToParameter = None,
    report_type: SearchReportTypeParameter = None,
    is_text_available: Annotated[
        Optional[bool],
        Field(
            description="true keeps the reports whose text the site holds, and false keeps those without it."
        ),
    ] = None,
    ministry_slug: MinistryFilterParameter = None,
    sort: SortParameter = SearchSort.RELEVANCE,
    page: SearchPageParameter = 1,
    page_size: PageSizeParameter = _DEFAULT_PAGE_SIZE,
) -> str:
    with _raise_app_error_as_tool_error():
        validate_can_search_date_range(date_from, date_to)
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
            _get_response_for_stored_filters,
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
            parliament_number,
            None,
        ),
        get_search_session,
        ctx,
    )


@mcp_server.tool(
    title=_SEARCH_REPORT_MATCHES_TITLE,
    description=_SEARCH_REPORT_MATCHES_DESCRIPTION,
    annotations=_get_read_only_annotations(_SEARCH_REPORT_MATCHES_TITLE),
    structured_output=False,
)
def search_report_matches(
    ctx: Context,
    query: QueryParameter = "",
    parliament_number: ParliamentNumberParameter = None,
    date_from: DateFromParameter = None,
    date_to: DateToParameter = None,
    report_type: SearchReportTypeParameter = None,
    person_id: PersonFilterParameter = None,
    act_sso_code: ActFilterParameter = None,
    ministry_slug: MinistryFilterParameter = None,
    asked_by_person_id: AskedByFilterParameter = None,
    sort: SortParameter = SearchSort.RELEVANCE,
    page: SearchPageParameter = 1,
    page_size: PageSizeParameter = _DEFAULT_PAGE_SIZE,
) -> str:
    with _raise_app_error_as_tool_error():
        validate_can_search_date_range(date_from, date_to)
        validate_can_search_report_matches(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            person_id,
            act_sso_code,
            ministry_slug,
            asked_by_person_id,
        )
    return _get_tool_answer(
        partial(
            _get_response_for_stored_filters,
            partial(
                search_service.search_report_matches,
                query,
                parliament_number,
                date_from,
                date_to,
                report_type,
                person_id,
                act_sso_code,
                ministry_slug,
                asked_by_person_id,
                sort,
                page,
                page_size,
            ),
            parliament_number,
            person_id,
        ),
        get_search_session,
        ctx,
    )


@mcp_server.tool(
    title=_GET_ALL_PERSONS_TITLE,
    description=_GET_ALL_PERSONS_DESCRIPTION,
    annotations=_get_read_only_annotations(_GET_ALL_PERSONS_TITLE),
    structured_output=False,
)
def get_all_persons(
    ctx: Context,
    parliament_number: ParliamentNumberParameter = None,
    party: Annotated[
        Optional[str],
        Field(
            min_length=1,
            pattern=NO_NUL_BYTE_PATTERN,
            description="Keeps the members of one party. Give the full name exactly, such as People's Action Party or Workers' Party.",
        ),
    ] = None,
    constituency: Annotated[
        Optional[str],
        Field(
            min_length=1,
            pattern=NO_NUL_BYTE_PATTERN,
            description="Keeps the members whose constituency name holds these letters, ignoring case, such as Ang Mo Kio.",
        ),
    ] = None,
    name: Annotated[
        Optional[str],
        Field(
            min_length=1,
            max_length=_MAX_PERSON_NAME_LENGTH,
            pattern=NO_NUL_BYTE_PATTERN,
            description="All or part of a person's name.",
        ),
    ] = None,
) -> str:
    return _get_tool_answer(
        partial(_get_person_list, name, parliament_number, party, constituency),
        get_session,
        ctx,
    )


@mcp_server.tool(
    title=_GET_PERSON_TITLE,
    description=_GET_PERSON_DESCRIPTION,
    annotations=_get_read_only_annotations(_GET_PERSON_TITLE),
    structured_output=False,
)
def get_person(
    person_id: PersonIdParameter,
    ctx: Context,
) -> str:
    return _get_tool_answer(
        partial(person_service.get_person, person_id), get_session, ctx
    )


@mcp_server.tool(
    title=_GET_PERSON_REPORTS_TITLE,
    description=_GET_PERSON_REPORTS_DESCRIPTION,
    annotations=_get_read_only_annotations(_GET_PERSON_REPORTS_TITLE),
    structured_output=False,
)
def get_person_reports(
    person_id: PersonIdParameter,
    ctx: Context,
    page: Annotated[
        Page,
        Field(description="The page of reports, counting from 1."),
    ] = 1,
    page_size: PageSizeParameter = _DEFAULT_PAGE_SIZE,
    report_filter: Annotated[
        Optional[PersonReportFilter],
        Field(description="asked lists only the questions the person asked."),
    ] = None,
    report_type: ReportTypeParameter = None,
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
