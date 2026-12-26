from datetime import date
from typing import Optional

from enums import SearchReportType
from exceptions.search import (
    SearchConnectorWithoutOperandException,
    SearchDateRangeReversedException,
    SearchExcludedWordsOnlyException,
    SearchFilterRequiredException,
    SearchTooManyAlternativesException,
    SearchTooManyDistanceChecksException,
    SearchWildcardInNegatedProximityException,
    SearchWildcardRootTooShortException,
)
from utils.search_query import (
    get_search_query_distance_check_count,
    get_search_query_group_count,
    is_connector_without_operand_in_query,
    is_query_only_excluded_words,
    is_short_wildcard_root_in_query,
    is_wildcard_in_negated_proximity_in_query,
)

# NOTE: brackets multiply OR groups, and a query with quotes checks each group row by row; on the replica, quoted phrases in 16 groups took 4 seconds and in 32 groups 12 to 16, past the 10-second limit
MAX_SEARCH_QUERY_GROUP_COUNT = 16

# NOTE: each connector checks one phrase per distance up to n + 1, per pair of words and per order, against every paragraph holding the words; on the desktop copy 52 checks on common words ranked in 0.46 s, 208 in 7.0 s and 832 in 13.7 s, past the 10-second limit
MAX_SEARCH_DISTANCE_CHECK_COUNT = 104


def validate_can_search_speeches(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    person_id: Optional[int],
    constituency: Optional[str],
    act_sso_code: Optional[str],
    ministry_slug: Optional[str],
    asked_by_person_id: Optional[int],
) -> None:
    if (
        query.strip() == ""
        and parliament_number is None
        and date_from is None
        and date_to is None
        and report_type is None
        and person_id is None
        and constituency is None
        and act_sso_code is None
        and ministry_slug is None
        and asked_by_person_id is None
    ):
        raise SearchFilterRequiredException
    if is_connector_without_operand_in_query(query):
        raise SearchConnectorWithoutOperandException
    if is_short_wildcard_root_in_query(query):
        raise SearchWildcardRootTooShortException
    if get_search_query_group_count(query) > MAX_SEARCH_QUERY_GROUP_COUNT:
        raise SearchTooManyAlternativesException
    if is_wildcard_in_negated_proximity_in_query(query):
        raise SearchWildcardInNegatedProximityException
    if get_search_query_distance_check_count(query) > MAX_SEARCH_DISTANCE_CHECK_COUNT:
        raise SearchTooManyDistanceChecksException
    if (
        is_query_only_excluded_words(query)
        and person_id is None
        and constituency is None
    ):
        raise SearchExcludedWordsOnlyException


def validate_can_search_reports(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    is_text_available: Optional[bool],
    ministry_slug: Optional[str],
) -> None:
    if (
        query.strip() == ""
        and parliament_number is None
        and date_from is None
        and date_to is None
        and report_type is None
        and is_text_available is None
        and ministry_slug is None
    ):
        raise SearchFilterRequiredException
    if is_connector_without_operand_in_query(query):
        raise SearchConnectorWithoutOperandException
    if is_short_wildcard_root_in_query(query):
        raise SearchWildcardRootTooShortException
    if get_search_query_group_count(query) > MAX_SEARCH_QUERY_GROUP_COUNT:
        raise SearchTooManyAlternativesException
    if is_wildcard_in_negated_proximity_in_query(query):
        raise SearchWildcardInNegatedProximityException
    if get_search_query_distance_check_count(query) > MAX_SEARCH_DISTANCE_CHECK_COUNT:
        raise SearchTooManyDistanceChecksException
    if is_query_only_excluded_words(query):
        raise SearchExcludedWordsOnlyException


def validate_can_search_report_matches(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    person_id: Optional[int],
    act_sso_code: Optional[str],
    ministry_slug: Optional[str],
    asked_by_person_id: Optional[int],
) -> None:
    if (
        query.strip() == ""
        and parliament_number is None
        and date_from is None
        and date_to is None
        and report_type is None
        and person_id is None
        and act_sso_code is None
        and ministry_slug is None
        and asked_by_person_id is None
    ):
        raise SearchFilterRequiredException
    if is_connector_without_operand_in_query(query):
        raise SearchConnectorWithoutOperandException
    if is_short_wildcard_root_in_query(query):
        raise SearchWildcardRootTooShortException
    if get_search_query_group_count(query) > MAX_SEARCH_QUERY_GROUP_COUNT:
        raise SearchTooManyAlternativesException
    if is_wildcard_in_negated_proximity_in_query(query):
        raise SearchWildcardInNegatedProximityException
    if get_search_query_distance_check_count(query) > MAX_SEARCH_DISTANCE_CHECK_COUNT:
        raise SearchTooManyDistanceChecksException
    if is_query_only_excluded_words(query):
        raise SearchExcludedWordsOnlyException


def validate_can_search_divisions(query: str) -> None:
    validate_can_search_report_matches(
        query, None, None, None, None, None, None, None, None
    )


def validate_can_search_absent_words(query: str) -> None:
    validate_can_get_report_matched_words(query)


def validate_can_search_date_range(
    date_from: Optional[date], date_to: Optional[date]
) -> None:
    if date_from is None or date_to is None:
        return
    if date_from > date_to:
        raise SearchDateRangeReversedException


def validate_can_get_report_matched_words(words: str) -> None:
    if is_connector_without_operand_in_query(words):
        raise SearchConnectorWithoutOperandException
    if is_short_wildcard_root_in_query(words):
        raise SearchWildcardRootTooShortException
    if get_search_query_group_count(words) > MAX_SEARCH_QUERY_GROUP_COUNT:
        raise SearchTooManyAlternativesException
    if is_wildcard_in_negated_proximity_in_query(words):
        raise SearchWildcardInNegatedProximityException
    if get_search_query_distance_check_count(words) > MAX_SEARCH_DISTANCE_CHECK_COUNT:
        raise SearchTooManyDistanceChecksException
