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
    BILL_NOT_FOUND = "bill.not_found"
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
    SEAT_CONSTITUENCY_NOT_FOUND = "seat.constituency_not_found"
    ENDPOINT_NOT_FOUND = "endpoint.not_found"
    OFFICE_MINISTRY_NOT_FOUND = "office.ministry_not_found"
    OFFICE_MEMBERSHIP_NOT_FOUND = "office.membership_not_found"
    DIVISION_NOT_FOUND = "division.not_found"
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
        "No report matches the supplied slug.",
    ),
    ErrorCode.REPORT_TAKEN_DOWN: ErrorSpec(
        status.HTTP_410_GONE,
        "Report taken down.",
        "The archive has taken down this report.",
    ),
    ErrorCode.REPORT_PICTURE_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Picture not found.",
        "The report has no picture with the supplied hash.",
    ),
    ErrorCode.SITTING_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Sitting not found.",
        "No sitting matches the supplied date.",
    ),
    ErrorCode.SITTING_FILTER_REQUIRED: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The sittings list has no Parliament, Assembly term or year.",
        "Supply a Parliament number, Legislative Assembly election year, or calendar year.",
    ),
    ErrorCode.PERSON_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Person not found.",
        "No person matches the supplied id.",
    ),
    ErrorCode.BILL_NOT_FOUND: ErrorSpec(status.HTTP_404_NOT_FOUND, "Bill not found."),
    ErrorCode.ACT_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Act not found.",
        "No Act matches the supplied SSO code.",
    ),
    ErrorCode.SITEMAP_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND, "Sitemap not found."
    ),
    ErrorCode.SEARCH_TIMED_OUT: ErrorSpec(
        status.HTTP_503_SERVICE_UNAVAILABLE,
        "The search took too long and was stopped.",
        "The search exceeded its time limit. Narrow it with more words or filters.",
    ),
    ErrorCode.SEARCH_FILTER_REQUIRED: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has no words and no filter.",
        "Supply search words or a filter that can be used without them.",
    ),
    ErrorCode.SEARCH_BUSY: ErrorSpec(
        status.HTTP_429_TOO_MANY_REQUESTS,
        "Search is busy.",
        "Too many searches are running at once.",
    ),
    ErrorCode.SEARCH_RATE_LIMITED: ErrorSpec(
        status.HTTP_429_TOO_MANY_REQUESTS,
        "Search is rate limited.",
        "This IP address has exceeded the search rate limit.",
    ),
    ErrorCode.SEARCH_EXCLUDED_WORDS_ONLY: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has only excluded words.",
        "The search contains only excluded words without a person or constituency filter.",
    ),
    ErrorCode.SEARCH_TOO_MANY_ALTERNATIVES: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has too many alternatives.",
        "The search expands to more than 16 alternatives.",
    ),
    ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has a connector without a usable word or phrase.",
        "A connector lacks a word or phrase on one side.",
    ),
    ErrorCode.SEARCH_WILDCARD_ROOT_TOO_SHORT: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has too few letters before a wildcard.",
        "A wildcard has fewer than three letters before it.",
    ),
    ErrorCode.SEARCH_TOO_MANY_DISTANCE_CHECKS: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has too many word-distance checks.",
        "The search needs too many word-distance checks. Use fewer connectors or shorter distances.",
    ),
    ErrorCode.SEARCH_WILDCARD_IN_NEGATED_PROXIMITY: ErrorSpec(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "The search has a wildcard in linked words with an exclusion.",
        "A word-distance condition combines a wildcard with an exclusion. Replace the wildcard with a whole word.",
    ),
    ErrorCode.SEARCH_CONSTITUENCY_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Constituency not found.",
        "No membership records the supplied constituency name.",
    ),
    ErrorCode.SEARCH_MINISTRY_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Ministry not found.",
        "The supplied slug does not identify a ministry available for search.",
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
        "No ministry, portfolio, or office matches the supplied slug.",
    ),
    ErrorCode.OFFICE_MEMBERSHIP_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND, "Membership not found."
    ),
    ErrorCode.DIVISION_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND, "Division not found."
    ),
    ErrorCode.LEGISLATIVE_ASSEMBLY_NOT_FOUND: ErrorSpec(
        status.HTTP_404_NOT_FOUND,
        "Legislative Assembly not found.",
        "No Legislative Assembly term matches the supplied election year.",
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
