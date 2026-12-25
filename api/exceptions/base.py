from dataclasses import dataclass
from enum import StrEnum, unique
from typing import Final, Mapping, TypedDict

from fastapi import HTTPException, status


@unique
class ErrorCode(StrEnum):
    REPORT_NOT_FOUND = "report.not_found"
    REPORT_TAKEN_DOWN = "report.taken_down"
    REPORT_PICTURE_NOT_FOUND = "report.picture_not_found"
    SITTING_NOT_FOUND = "sitting.not_found"
    SITTING_FILTER_REQUIRED = "sitting.filter_required"
    PERSON_NOT_FOUND = "person.not_found"
    ACT_NOT_FOUND = "act.not_found"
    SITEMAP_NOT_FOUND = "sitemap.not_found"
    SEARCH_TIMED_OUT = "search.timed_out"
    SEARCH_FILTER_REQUIRED = "search.filter_required"
    SEARCH_BUSY = "search.busy"
    SEARCH_RATE_LIMITED = "search.rate_limited"
    SEARCH_EXCLUDED_WORDS_ONLY = "search.excluded_words_only"
    SEARCH_TOO_MANY_ALTERNATIVES = "search.too_many_alternatives"
    SEARCH_CONNECTOR_WITHOUT_OPERAND = "search.connector_without_operand"
    SEARCH_WILDCARD_ROOT_TOO_SHORT = "search.wildcard_root_too_short"
    SEARCH_TOO_MANY_DISTANCE_CHECKS = "search.too_many_distance_checks"
    SEARCH_WILDCARD_IN_NEGATED_PROXIMITY = "search.wildcard_in_negated_proximity"
    SEARCH_CONSTITUENCY_NOT_FOUND = "search.constituency_not_found"
    SEARCH_MINISTRY_NOT_FOUND = "search.ministry_not_found"
    SEARCH_DATE_RANGE_REVERSED = "search.date_range_reversed"
    PARLIAMENT_NOT_FOUND = "parliament.not_found"
    PERSON_PARTY_NOT_FOUND = "person.party_not_found"
    SEAT_CONSTITUENCY_NOT_FOUND = "seat.constituency_not_found"
    ENDPOINT_NOT_FOUND = "endpoint.not_found"
    OFFICE_MINISTRY_NOT_FOUND = "office.ministry_not_found"
    DIVISION_NOT_FOUND = "division.not_found"
    BUDGET_NOT_FOUND = "budget.not_found"
    LEGISLATIVE_ASSEMBLY_NOT_FOUND = "legislative_assembly.not_found"
    LEGISLATIVE_ASSEMBLY_SITTING_OUTSIDE_TERMS = (
        "legislative_assembly.sitting_outside_terms"
    )


@dataclass(frozen=True, slots=True)
class ErrorSpec:
    status_code: int
    message: str
    public_line: str = ""


class ErrorDetail(TypedDict):
    error_code: ErrorCode
    message: str


ERRORS: Final[Mapping[ErrorCode, ErrorSpec]] = {
    ErrorCode.REPORT_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Report not found.",
        "Report not found.",
    ),
    ErrorCode.REPORT_TAKEN_DOWN: ErrorSpec(
        status.HTTP_410_GONE,
        "Report taken down.",
        "Report taken down.",
    ),
    ErrorCode.REPORT_PICTURE_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Picture not found.",
        "Picture not found for this report.",
    ),
    ErrorCode.SITTING_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Sitting not found.",
        "Sitting not found.",
    ),
    ErrorCode.SITTING_FILTER_REQUIRED: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The sittings list has no Parliament, Assembly term or year.",
        "Set `parliament_number`, `assembly_election_year`, or `year`.",
    ),
    ErrorCode.PERSON_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Person not found.",
        "Person not found.",
    ),
    ErrorCode.ACT_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Act not found.",
        "Act not found.",
    ),
    ErrorCode.SITEMAP_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND, "Sitemap not found."
    ),
    ErrorCode.SEARCH_TIMED_OUT: ErrorSpec(
        status.HTTP_503_SERVICE_UNAVAILABLE,
        "The search took too long and was stopped.",
        "Search timed out; narrow the query.",
    ),
    ErrorCode.SEARCH_FILTER_REQUIRED: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has no words and no filter.",
        "Provide `q` or a filter.",
    ),
    ErrorCode.SEARCH_BUSY: ErrorSpec(
        status.HTTP_429_TOO_MANY_REQUESTS,
        "Search is busy.",
        "Too many concurrent searches.",
    ),
    ErrorCode.SEARCH_RATE_LIMITED: ErrorSpec(
        status.HTTP_429_TOO_MANY_REQUESTS,
        "Search is rate limited.",
        "Search rate limit exceeded.",
    ),
    ErrorCode.SEARCH_EXCLUDED_WORDS_ONLY: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has only excluded words.",
        "Only excluded words given without `person_id` or `constituency`.",
    ),
    ErrorCode.SEARCH_TOO_MANY_ALTERNATIVES: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has too many alternatives.",
        "More than 16 alternatives.",
    ),
    ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has a connector without a usable word or phrase.",
        "Connector missing a word or phrase.",
    ),
    ErrorCode.SEARCH_WILDCARD_ROOT_TOO_SHORT: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has too few letters before a wildcard.",
        "Wildcard needs at least 3 leading letters.",
    ),
    ErrorCode.SEARCH_TOO_MANY_DISTANCE_CHECKS: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has too many word-distance checks.",
        "Too many proximity checks.",
    ),
    ErrorCode.SEARCH_WILDCARD_IN_NEGATED_PROXIMITY: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has a wildcard in linked words with an exclusion.",
        "Wildcard combined with exclusion in a proximity query.",
    ),
    ErrorCode.SEARCH_CONSTITUENCY_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Constituency not found.",
        "Constituency not found.",
    ),
    ErrorCode.SEARCH_MINISTRY_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Ministry not found.",
        "Ministry not found.",
    ),
    ErrorCode.SEARCH_DATE_RANGE_REVERSED: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT, "date_from is after date_to."
    ),
    ErrorCode.PARLIAMENT_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND, "Parliament not found."
    ),
    ErrorCode.PERSON_PARTY_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND, "Party not found."
    ),
    ErrorCode.SEAT_CONSTITUENCY_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND, "Seat constituency not found."
    ),
    ErrorCode.ENDPOINT_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND, "Endpoint not found."
    ),
    ErrorCode.OFFICE_MINISTRY_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Ministry not found.",
        "Ministry, portfolio, or office not found.",
    ),
    ErrorCode.DIVISION_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Recorded vote not found.",
        "Recorded vote or report not found.",
    ),
    ErrorCode.BUDGET_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Budget not found.",
        "Budget not found.",
    ),
    ErrorCode.LEGISLATIVE_ASSEMBLY_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Legislative Assembly not found.",
        "Legislative Assembly term not found.",
    ),
    ErrorCode.LEGISLATIVE_ASSEMBLY_SITTING_OUTSIDE_TERMS: ErrorSpec(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "Sitting outside every Legislative Assembly term.",
    ),
}


class AppHttpExceptionBase(HTTPException):
    def __init__(self, error_code: ErrorCode):
        error_spec = ERRORS[error_code]
        detail: ErrorDetail = ErrorDetail(
            error_code=error_code, message=error_spec.message
        )
        super().__init__(status_code=error_spec.status_code, detail=detail)
        self.error_code: ErrorCode = error_code
        self.error_message: str = error_spec.message
