from dataclasses import dataclass, replace
from datetime import date, datetime
from math import ceil
from typing import Optional

from sqlmodel import Session

from crud.act import CRUDAct
from crud.act_history_entry import CRUDActHistoryEntry
from crud.bill_report import CRUDBillReport
from crud.bill_stage_line import CRUDBillStageLine
from crud.division import CRUDDivision
from crud.membership import CRUDMembership
from crud.person import CRUDPerson
from crud.recorded_dissent import CRUDRecordedDissent
from crud.report import CRUDReport
from crud.report_asker import CRUDReportAsker
from crud.report_search import (
    CRUDReportSearch,
    CRUDReportSearchWildcardWord,
    CRUDReportSearchWord,
    ReportMatchIds,
)
from crud.report_search_word_mask import CRUDReportSearchWordMask
from crud.speech import CRUDSpeech
from database.person import Person
from database.report import Report
from database.speech import Speech
from enums import (
    BillReportRole,
    BillStage,
    ReportType,
    ReportTypeGroup,
    SearchEndpoint,
    SearchReportType,
    SearchSort,
)
from exceptions.office import OfficeMinistryNotFoundException
from exceptions.person import PersonNotFoundException
from exceptions.report import ReportNotFoundException, ReportTakenDownException
from exceptions.search import (
    SearchConstituencyNotFoundException,
    SearchMinistryNotFoundException,
)
from middleware.bill import get_bill_id_to_visible_bill
from middleware.membership import get_membership_id_to_person
from middleware.ministry_budget import get_ministry_budget_report_ids
from middleware.ministry_page import (
    MinistryPage,
    MinistryPageKind,
    MinistryPageReading,
    get_ministry_page_by_slug,
    get_ministry_page_ministry_ids,
    get_ministry_page_reading,
)
from middleware.repealed_act import get_validated_repealed_act
from middleware.report_link import get_report_id_to_link_lines
from middleware.search_slot import hold_search_slot
from middleware.takedown import get_taken_down_report_ids, is_report_slug_taken_down
from schemas.report_link import ReportLinkLineData
from schemas.search import (
    AbsentWordData,
    AddedFormData,
    ReportMatchData,
    ReportWordsMatchData,
    SearchAbsentWordsResponse,
    SearchDivisionsResponse,
    SearchReportMatchesResponse,
    SearchReportsResponse,
    SearchSpeechesResponse,
    SpeechMatchData,
)
from utils.bill_reading_label import get_bill_reading_label
from utils.markdown_text import strip_markdown
from utils.person_slug import get_person_slug
from utils.phrase_masks import get_phrase_word_masks, is_phrase_masked
from utils.report_link import is_parliamentary_question
from utils.report_slug import get_report_id_candidates, get_report_slug
from utils.search_query import (
    ReportSearchGroup,
    ReportSearchUnit,
    SearchQueryTerm,
    get_added_forms,
    get_indexed_word_count,
    get_plain_word_to_websearch_queries,
    get_report_search_groups,
    get_report_search_websearch_queries,
    get_tsquery_lexemes,
    is_query_only_excluded_words,
    is_quote_in_query,
    is_stop_word_in_term,
)
from utils.sitting_date import ONE_DAY
from utils.speaker_label import CHAIR_SPEAKER_LABEL_PATTERN
from utils.speech_link import get_speech_anchor
from utils.spelling_suggestion import get_suggested_word, get_suggestion_candidates
from utils.transcript_snippet import get_transcript_snippet

_MAX_COUNTED_MATCHES = 1_000
_PHRASE_ALONE_MAX_COUNTED_MATCHES = 100
# NOTE: a walk statement reads at most 6,000 reports' paragraphs; a much longer list in one statement changes plan and reads far more
_PHRASE_WALK_BATCH_REPORT_COUNTS = (100, 500, 2_000, 6_000)
# NOTE: a batch is at most this many times the reports already checked, so a slow start in the first 100 does not send 2,000 reports to a walk that 500 would have finished
_PHRASE_WALK_MAX_BATCH_GROWTH = 5
_PHRASE_COUNT_STEP = 100
_PHRASE_WALK_MAX_REPORT_COUNT = 5_000
_PHRASE_MAX_PARAGRAPH_COUNT = 500
_PHRASE_MAX_FILTERED_CANDIDATE_COUNT = 8_000
_MAX_CANDIDATE_REPORT_COUNT = 1_000_000
MAX_SEARCH_PAGE = 50
_CHAIR_WORD_PATTERN = r"(?i)speaker|chairman"
# NOTE: BM25's usual saturation, so each further mention of a word adds less and a debate's hundred mentions do not bury a short report's ten
_REPORT_MATCH_TERM_FREQUENCY_SATURATION = 1.2
# NOTE: above BM25's usual 0.75; on the tuning runs 0.8 to 1.0 kept Budget and Address debates out of the top 3, 0.75 put fewer origin reports in the top 10, and 0.5 let those debates into the top 3
_REPORT_MATCH_LENGTH_NORMALIZATION = 0.9
# NOTE: a word in the title counts as 5 more mentions; on the tuning runs this put 4 of 5 origin reports in the top 10, a separate title score 2 or 3, and no title weight 3
_REPORT_MATCH_TITLE_MENTION_BONUS = 5
# NOTE: 16,383 words, where the report vector stops counting positions, at the record's mean of 5.94 characters a word
_REPORT_MATCH_MAX_CHARACTER_COUNT = 97_300
# NOTE: 8 counted words make 56 combinations of 5 and 9 words make 126, so from 9 words the index reads any one word and the row check counts the rest
_REPORT_MATCH_MAX_PREFILTER_COMBINATION_COUNT = 70


@dataclass(frozen=True)
class _RankedReports:
    report_ids: list[int]
    # NOTE: empty for a list sorted by relevance, which has no sitting to keep whole
    report_id_to_sitting_date: dict[int, datetime]


@dataclass(frozen=True)
class _DateRange:
    date_from: Optional[date]
    date_to: Optional[date]


@dataclass(frozen=True)
class _SpeechMatches:
    speeches: list[Speech]
    match_count: int


@dataclass(frozen=True)
class _SpeechPage:
    speeches: list[Speech]
    match_count: int
    is_next_page_available: bool


def _get_max_counted_matches(is_phrase_alone: bool) -> int:
    if is_phrase_alone:
        return _PHRASE_ALONE_MAX_COUNTED_MATCHES
    return _MAX_COUNTED_MATCHES


def _get_membership_ids(
    person_id: Optional[int], constituency: Optional[str], session: Session
) -> Optional[list[int]]:
    if constituency is not None:
        memberships_at_location = CRUDMembership(session).get_all_by_location_name(
            constituency
        )
        if not memberships_at_location:
            raise SearchConstituencyNotFoundException
        return [
            membership.id
            for membership in memberships_at_location
            if person_id is None or membership.person_id == person_id
        ]
    if person_id is None:
        return None
    return [
        membership.id
        for membership in CRUDMembership(session).get_all_by_person_id(person_id)
    ]


def _get_excluded_speaker_patterns(constituency: Optional[str]) -> tuple[str, ...]:
    if constituency is None:
        return ()
    # NOTE: lines spoken from the chair are credited to the presiding member, so without this a Speaker's seat opens on procedure such as "Go ahead." instead of what its members said; the person filter keeps them
    return (_CHAIR_WORD_PATTERN, CHAIR_SPEAKER_LABEL_PATTERN)


def _is_query_without_search_words(query: str) -> bool:
    return query.strip() == "" or is_query_only_excluded_words(query)


def _get_validated_report(report_slug: str, session: Session) -> Report:
    for report_id in get_report_id_candidates(report_slug):
        report = CRUDReport(session).get_by_report_id(report_id)
        if report is None:
            continue
        if is_report_slug_taken_down(report.report_id):
            raise ReportTakenDownException
        return report
    raise ReportNotFoundException


def _get_act_bill_ids(act_sso_code: str, session: Session) -> list[int]:
    act = CRUDAct(session).get_by_sso_code(act_sso_code)
    if act is None:
        return get_validated_repealed_act(act_sso_code, session).bill_ids
    entries = CRUDActHistoryEntry(session).get_all_by_act_id(act.id)
    return sorted(
        {
            bill_id
            for bill_id in [act.bill_id, *[entry.bill_id for entry in entries]]
            if bill_id is not None
        }
    )


def _get_act_report_ids(
    act_sso_code: str, excluded_report_ids: list[int], session: Session
) -> list[int]:
    bill_id_to_visible_bill = get_bill_id_to_visible_bill(
        _get_act_bill_ids(act_sso_code, session), excluded_report_ids, session
    )
    return sorted(
        {
            report.id
            for visible_bill in bill_id_to_visible_bill.values()
            for report in visible_bill.reports
        }
    )


def _get_validated_ministry_page(
    ministry_slug: str, ministry_page_reading: MinistryPageReading
) -> MinistryPage:
    try:
        ministry_page = get_ministry_page_by_slug(ministry_page_reading, ministry_slug)
    except OfficeMinistryNotFoundException:
        raise SearchMinistryNotFoundException
    if ministry_page.kind != MinistryPageKind.MINISTRY:
        raise SearchMinistryNotFoundException
    return ministry_page


def _is_budget_type(report_type: Optional[SearchReportType]) -> bool:
    return (
        report_type == ReportType.BUDGET
        or report_type == ReportTypeGroup.BILLS_AND_BUDGET
    )


def _is_question_type(report_type: SearchReportType) -> bool:
    return report_type == ReportTypeGroup.QUESTION or is_parliamentary_question(
        report_type
    )


# NOTE: a Ministry search keeps the questions put to the ministry, and its Budget debates only when the chosen type covers the Budget (Royce, 31 December 2026), so a search with no type finds what it did before; no other type is matched to a ministry
def _get_ministry_report_ids(
    ministry_slug: str,
    report_type: Optional[SearchReportType],
    excluded_report_ids: list[int],
    session: Session,
) -> list[int]:
    ministry_page_reading = get_ministry_page_reading(session)
    ministry_page = _get_validated_ministry_page(ministry_slug, ministry_page_reading)
    if _is_budget_type(report_type):
        return sorted(
            set(
                get_ministry_budget_report_ids(
                    ministry_page, ministry_page_reading, session
                )
            )
            - set(excluded_report_ids)
        )
    if report_type is not None and not _is_question_type(report_type):
        return []
    return CRUDReport(
        session
    ).get_all_ids_by_report_put_to_ministry_ids_excluding_report_ids(
        get_ministry_page_ministry_ids(ministry_page_reading, ministry_page),
        excluded_report_ids,
    )


def _get_report_and_act_report_ids(
    report_slug: Optional[str],
    act_sso_code: Optional[str],
    excluded_report_ids: list[int],
    session: Session,
) -> Optional[list[int]]:
    if report_slug is None:
        if act_sso_code is None:
            return None
        return _get_act_report_ids(act_sso_code, excluded_report_ids, session)
    report = _get_validated_report(report_slug, session)
    if act_sso_code is None:
        return [report.id]
    if report.id in _get_act_report_ids(act_sso_code, excluded_report_ids, session):
        return [report.id]
    return []


def _get_asked_report_ids(
    asked_by_person_id: int, excluded_report_ids: list[int], session: Session
) -> list[int]:
    if CRUDPerson(session).get(asked_by_person_id) is None:
        raise PersonNotFoundException
    membership_ids = [
        membership.id
        for membership in CRUDMembership(session).get_all_by_person_id(
            asked_by_person_id
        )
    ]
    return sorted(
        set(
            CRUDReportAsker(session).get_all_report_ids_by_membership_ids(
                membership_ids
            )
        )
        - set(excluded_report_ids)
    )


def _get_report_ids(
    report_slug: Optional[str],
    act_sso_code: Optional[str],
    ministry_slug: Optional[str],
    report_type: Optional[SearchReportType],
    asked_by_person_id: Optional[int],
    excluded_report_ids: list[int],
    session: Session,
) -> Optional[list[int]]:
    report_ids = _get_report_and_act_report_ids(
        report_slug, act_sso_code, excluded_report_ids, session
    )
    if ministry_slug is not None:
        ministry_report_ids = _get_ministry_report_ids(
            ministry_slug, report_type, excluded_report_ids, session
        )
        report_ids = (
            ministry_report_ids
            if report_ids is None
            else sorted(set(report_ids) & set(ministry_report_ids))
        )
    if asked_by_person_id is None:
        return report_ids
    asked_report_ids = _get_asked_report_ids(
        asked_by_person_id, excluded_report_ids, session
    )
    if report_ids is None:
        return asked_report_ids
    return sorted(set(report_ids) & set(asked_report_ids))


def _get_latest_parliament_first_sitting_date(
    date_to: Optional[date], session: Session
) -> Optional[date]:
    latest_parliament_number = CRUDReport(
        session
    ).get_latest_parliament_number_by_max_sitting_date(date_to)
    if latest_parliament_number is None:
        return None
    first_sitting_date = CRUDReport(session).get_min_sitting_date_by_parliament_number(
        latest_parliament_number
    )
    if first_sitting_date is None:
        return None
    return first_sitting_date.date()


def _get_newest_first_date_ranges(
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    session: Session,
) -> list[_DateRange]:
    if parliament_number is not None:
        return [_DateRange(date_from, date_to)]
    latest_parliament_first_sitting_date = _get_latest_parliament_first_sitting_date(
        date_to, session
    )
    if latest_parliament_first_sitting_date is None:
        return [_DateRange(date_from, date_to)]
    if date_from is not None and latest_parliament_first_sitting_date <= date_from:
        return [_DateRange(date_from, date_to)]
    # NOTE: the latest Parliament the search reaches, then everything older in one step, because walking each older Parliament on its own cost up to 54 statements and 218 ms for a word last common before 1965, against 5 statements and 35 ms
    return [
        _DateRange(latest_parliament_first_sitting_date, date_to),
        _DateRange(date_from, latest_parliament_first_sitting_date - ONE_DAY),
    ]


def _get_newest_first_speech_matches(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    constituency: Optional[str],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    limit: int,
    offset: int,
    page_end_report_count: Optional[int],
    is_phrase_alone: bool,
    session: Session,
) -> _SpeechMatches:
    # NOTE: newest first is the latest Parliament's matches and then the older ones, so each range is counted up to what is left of the cap to place the page's offset in it, and the walk stops once it holds the page and 1,001 matches, so a common word reads and sorts only the latest Parliament's matches; the cap grows to the page's end when a page size above 20 reaches past the 1,001st match
    match_limit = max(_get_max_counted_matches(is_phrase_alone) + 1, offset + limit)
    # NOTE: from offset 0 with limit covering the cap, the SELECT reads the same filtered rows up to the same cap as the COUNT unless a person is set, because only the COUNT adds a Parliament date range then; for a report list the range cuts none of them, because the scraper copies each report's sitting date onto its speeches and never changes it after (its build_speeches and the speech sitting_date migration), and a report's own date lies inside its Parliament's first and last report dates
    is_counted_from_selected_rows = (
        offset == 0 and limit >= match_limit and membership_ids is None
    )
    speeches: list[Speech] = []
    match_count = 0
    for date_range in _get_newest_first_date_ranges(
        parliament_number, date_from, date_to, session
    ):
        # NOTE: a page grouped by report needs no older speeches once the latest Parliament holds more reports than the page ends at, because a report sits in one range; only the count is left, and counting stops at the cap, where fetching a report list's older matches reads and sorts all of them: minister under Health fetched 4,926 to keep 307; with no report list and no person the index already returns them newest first and stops
        is_page_filled = (
            page_end_report_count is not None
            and report_ids is not None
            and len({speech.report_id for speech in speeches}) > page_end_report_count
        )
        if is_counted_from_selected_rows and not is_page_filled:
            range_speeches = CRUDSpeech(session).get_all_by_query_filtered(
                query,
                parliament_number,
                date_range.date_from,
                date_range.date_to,
                report_type,
                membership_ids,
                constituency,
                _get_excluded_speaker_patterns(constituency),
                excluded_report_ids,
                report_ids,
                SearchSort.DATE,
                limit - len(speeches),
                0,
                is_phrase_alone,
            )
            speeches.extend(range_speeches)
            match_count += len(range_speeches)
        else:
            range_match_count = CRUDSpeech(session).get_count_by_query_filtered(
                query,
                parliament_number,
                date_range.date_from,
                date_range.date_to,
                report_type,
                membership_ids,
                constituency,
                _get_excluded_speaker_patterns(constituency),
                excluded_report_ids,
                report_ids,
                match_limit - match_count,
                is_page_filled,
                is_phrase_alone,
            )
            range_offset = max(offset - match_count, 0)
            if (
                not is_page_filled
                and len(speeches) < limit
                and range_offset < range_match_count
            ):
                speeches.extend(
                    CRUDSpeech(session).get_all_by_query_filtered(
                        query,
                        parliament_number,
                        date_range.date_from,
                        date_range.date_to,
                        report_type,
                        membership_ids,
                        constituency,
                        _get_excluded_speaker_patterns(constituency),
                        excluded_report_ids,
                        report_ids,
                        SearchSort.DATE,
                        limit - len(speeches),
                        range_offset,
                        is_phrase_alone,
                    )
                )
            match_count += range_match_count
        if match_count == match_limit:
            break
    return _SpeechMatches(speeches, match_count)


def _get_speeches(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    constituency: Optional[str],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    sort: SearchSort,
    limit: int,
    offset: int,
    is_phrase_alone: bool,
    session: Session,
) -> list[Speech]:
    if _is_query_without_search_words(query):
        if membership_ids is None:
            return CRUDSpeech(session).get_all_filtered(
                parliament_number,
                date_from,
                date_to,
                report_type,
                excluded_report_ids,
                report_ids,
                sort,
                limit,
                offset,
            )
        return CRUDSpeech(session).get_all_by_membership_ids_filtered(
            membership_ids,
            constituency,
            _get_excluded_speaker_patterns(constituency),
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            excluded_report_ids,
            report_ids,
            sort,
            limit,
            offset,
        )
    return CRUDSpeech(session).get_all_by_query_filtered(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        membership_ids,
        constituency,
        _get_excluded_speaker_patterns(constituency),
        excluded_report_ids,
        report_ids,
        sort,
        limit,
        offset,
        is_phrase_alone,
    )


def _get_reports(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    is_text_available: Optional[bool],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    sort: SearchSort,
    limit: int,
    offset: int,
    session: Session,
) -> list[Report]:
    if query.strip() == "":
        return CRUDReport(session).get_all_filtered(
            parliament_number,
            date_from,
            date_to,
            report_type,
            is_text_available,
            excluded_report_ids,
            report_ids,
            sort,
            limit,
            offset,
        )
    return CRUDReport(session).get_all_by_title_query_filtered(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        is_text_available,
        excluded_report_ids,
        report_ids,
        sort,
        limit,
        offset,
    )


def _get_speech_match_count(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    constituency: Optional[str],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    is_phrase_alone: bool,
    session: Session,
) -> int:
    if _is_query_without_search_words(query):
        if membership_ids is None:
            return CRUDSpeech(session).get_count_filtered(
                parliament_number,
                date_from,
                date_to,
                report_type,
                excluded_report_ids,
                report_ids,
                _MAX_COUNTED_MATCHES + 1,
            )
        return CRUDSpeech(session).get_count_by_membership_ids_filtered(
            membership_ids,
            constituency,
            _get_excluded_speaker_patterns(constituency),
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            excluded_report_ids,
            report_ids,
            _MAX_COUNTED_MATCHES + 1,
        )
    return _get_newest_first_speech_matches(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        membership_ids,
        constituency,
        excluded_report_ids,
        report_ids,
        0,
        0,
        None,
        is_phrase_alone,
        session,
    ).match_count


def _get_report_match_count(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    is_text_available: Optional[bool],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    session: Session,
) -> int:
    if query.strip() == "":
        return CRUDReport(session).get_count_filtered(
            parliament_number,
            date_from,
            date_to,
            report_type,
            is_text_available,
            excluded_report_ids,
            report_ids,
            _MAX_COUNTED_MATCHES + 1,
        )
    return CRUDReport(session).get_count_by_title_query_filtered(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        is_text_available,
        excluded_report_ids,
        report_ids,
        _MAX_COUNTED_MATCHES + 1,
    )


def _get_report_id_to_speech_match_count(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    constituency: Optional[str],
    excluded_report_ids: list[int],
    report_ids: list[int],
    session: Session,
) -> dict[int, int]:
    if _is_query_without_search_words(query):
        if membership_ids is None:
            return CRUDSpeech(session).get_report_id_to_speech_count_filtered(
                parliament_number,
                date_from,
                date_to,
                report_type,
                excluded_report_ids,
                report_ids,
            )
        return CRUDSpeech(
            session
        ).get_report_id_to_speech_count_by_membership_ids_filtered(
            membership_ids,
            constituency,
            _get_excluded_speaker_patterns(constituency),
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            excluded_report_ids,
            report_ids,
        )
    return CRUDSpeech(session).get_report_id_to_speech_count_by_query_filtered(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        membership_ids,
        constituency,
        _get_excluded_speaker_patterns(constituency),
        excluded_report_ids,
        report_ids,
    )


def _get_speech_page(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    constituency: Optional[str],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    sort: SearchSort,
    page: int,
    page_size: int,
    rare_phrase_speeches: Optional[list[Speech]],
    is_phrase_alone: bool,
    session: Session,
) -> _SpeechPage:
    if rare_phrase_speeches is not None:
        page_start = (page - 1) * page_size
        speeches = rare_phrase_speeches[page_start : page_start + page_size + 1]
        return _SpeechPage(
            speeches[:page_size],
            len(rare_phrase_speeches),
            len(speeches) > page_size and page < MAX_SEARCH_PAGE,
        )
    if sort == SearchSort.DATE and not _is_query_without_search_words(query):
        newest_first_speech_matches = _get_newest_first_speech_matches(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            constituency,
            excluded_report_ids,
            report_ids,
            page_size + 1,
            (page - 1) * page_size,
            None,
            is_phrase_alone,
            session,
        )
        speeches = newest_first_speech_matches.speeches
        match_count = newest_first_speech_matches.match_count
    else:
        speeches = _get_speeches(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            constituency,
            excluded_report_ids,
            report_ids,
            sort,
            page_size + 1,
            (page - 1) * page_size,
            is_phrase_alone,
            session,
        )
        match_count = (
            len(speeches)
            if page == 1 and len(speeches) <= page_size
            else _get_speech_match_count(
                query,
                parliament_number,
                date_from,
                date_to,
                report_type,
                membership_ids,
                constituency,
                excluded_report_ids,
                report_ids,
                is_phrase_alone,
                session,
            )
        )
    return _SpeechPage(
        speeches[:page_size],
        match_count,
        len(speeches) > page_size and page < MAX_SEARCH_PAGE,
    )


def _get_first_speech_matches(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    constituency: Optional[str],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    sort: SearchSort,
    page_end_report_count: int,
    match_limit: int,
    is_phrase_alone: bool,
    session: Session,
) -> _SpeechMatches:
    if sort == SearchSort.DATE and not _is_query_without_search_words(query):
        return _get_newest_first_speech_matches(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            constituency,
            excluded_report_ids,
            report_ids,
            match_limit,
            0,
            page_end_report_count,
            is_phrase_alone,
            session,
        )
    speeches = _get_speeches(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        membership_ids,
        constituency,
        excluded_report_ids,
        report_ids,
        sort,
        match_limit,
        0,
        is_phrase_alone,
        session,
    )
    return _SpeechMatches(speeches, len(speeches))


# NOTE: the first speeches of each report come from their own read, so a report keeps its first matches however few of the counted matches it holds
def _get_report_first_speech_groups(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    constituency: Optional[str],
    excluded_report_ids: list[int],
    page_report_ids: list[Optional[int]],
    sort: SearchSort,
    matches_per_report: int,
    session: Session,
) -> list[list[Speech]]:
    report_id_to_speeches: dict[Optional[int], list[Speech]] = {
        report_id: [] for report_id in page_report_ids
    }
    for speech in CRUDSpeech(session).get_all_first_per_report_by_query_filtered(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        membership_ids,
        constituency,
        _get_excluded_speaker_patterns(constituency),
        excluded_report_ids,
        [report_id for report_id in page_report_ids if report_id is not None],
        sort,
        matches_per_report,
    ):
        report_id_to_speeches[speech.report_id].append(speech)
    return list(report_id_to_speeches.values())


def _get_speech_page_grouped_by_report(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    constituency: Optional[str],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    sort: SearchSort,
    page: int,
    page_size: int,
    matches_per_report: int,
    rare_phrase_speeches: Optional[list[Speech]],
    is_phrase_alone: bool,
    session: Session,
) -> _SpeechPage:
    max_counted_matches = _get_max_counted_matches(is_phrase_alone)
    first_speech_matches = (
        _SpeechMatches(rare_phrase_speeches, len(rare_phrase_speeches))
        if rare_phrase_speeches is not None
        else _get_first_speech_matches(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            constituency,
            excluded_report_ids,
            report_ids,
            sort,
            page * page_size,
            max_counted_matches + 1,
            is_phrase_alone,
            session,
        )
    )
    report_id_to_speeches: dict[Optional[int], list[Speech]] = {}
    # NOTE: the reports come from the first matches total_count stops at, 1,000 or 100 for a quoted phrase alone, so the last page ends where "Showing the first 1,000" or "Showing the first 100" says it does
    for speech in first_speech_matches.speeches[:max_counted_matches]:
        report_speeches = report_id_to_speeches.setdefault(speech.report_id, [])
        if len(report_speeches) < matches_per_report:
            report_speeches.append(speech)
    report_speech_groups = list(report_id_to_speeches.values())
    page_start = (page - 1) * page_size
    page_report_ids = list(report_id_to_speeches)[page_start : page_start + page_size]
    if is_phrase_alone:
        page_report_speech_groups = _get_report_first_speech_groups(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            constituency,
            excluded_report_ids,
            page_report_ids,
            sort,
            matches_per_report,
            session,
        )
    else:
        page_report_speech_groups = report_speech_groups[
            page_start : page_start + page_size
        ]
    return _SpeechPage(
        [
            speech
            for report_speeches in page_report_speech_groups
            for speech in report_speeches
        ],
        first_speech_matches.match_count,
        len(report_speech_groups) > page_start + page_size and page < MAX_SEARCH_PAGE,
    )


def _get_sprs_report_id_to_reading_label(
    reports: list[Report], excluded_report_ids: list[int], session: Session
) -> dict[str, str]:
    report_id_to_sprs_report_id = {
        report.id: report.report_id
        for report in reports
        if report.report_type == ReportType.BILL
    }
    if report_id_to_sprs_report_id == {}:
        return {}
    sprs_report_id_to_bill_id: dict[str, int] = {}
    for bill_report in sorted(
        CRUDBillReport(session).get_all_by_sprs_report_ids_excluding_report_ids(
            list(report_id_to_sprs_report_id.values()), excluded_report_ids
        ),
        key=lambda bill_report: bill_report.id,
    ):
        sprs_report_id_to_bill_id.setdefault(
            report_id_to_sprs_report_id[bill_report.report_id], bill_report.bill_id
        )
    bill_id_to_visible_bill = get_bill_id_to_visible_bill(
        sorted(set(sprs_report_id_to_bill_id.values())), excluded_report_ids, session
    )
    bill_id_to_reading_reports = {
        bill_id: [
            report
            for report in visible_bill.reports
            if visible_bill.sprs_report_id_to_role[report.report_id]
            == BillReportRole.READING
        ]
        for bill_id, visible_bill in bill_id_to_visible_bill.items()
    }
    sprs_report_id_to_stages: dict[str, list[BillStage]] = {}
    for stage_line in CRUDBillStageLine(
        session
    ).get_all_by_sprs_report_ids_excluding_report_ids(
        [
            reading_report.report_id
            for reading_reports in bill_id_to_reading_reports.values()
            for reading_report in reading_reports
        ],
        excluded_report_ids,
    ):
        sprs_report_id_to_stages.setdefault(stage_line.sprs_report_id, []).append(
            stage_line.stage
        )
    sprs_report_id_to_reading_label: dict[str, str] = {}
    for bill_id, reading_reports in bill_id_to_reading_reports.items():
        earlier_stages: set[BillStage] = set()
        for reading_report in reading_reports:
            stages = sprs_report_id_to_stages.get(reading_report.report_id, [])
            if sprs_report_id_to_bill_id.get(reading_report.report_id) == bill_id:
                sprs_report_id_to_reading_label[reading_report.report_id] = (
                    get_bill_reading_label(stages, reading_report.title, earlier_stages)
                )
            earlier_stages.update(stages)
    return sprs_report_id_to_reading_label


def _get_speech_match_data(
    speech: Speech,
    report: Report,
    person: Optional[Person],
    snippet: str,
    report_match_count: int,
    report_links: list[ReportLinkLineData],
    division_count: int,
    reading_label: str,
) -> SpeechMatchData:
    return SpeechMatchData(
        report_slug=get_report_slug(report.report_id),
        title=report.title,
        subtitle=report.subtitle or "",
        report_type=report.report_type,
        sitting_date=report.sitting_date.date(),
        parliament_number=report.parliament_number,
        ordinal=speech.ordinal,
        speaker_label=speech.speaker or "",
        kind=speech.kind,
        person_id=person.id if person is not None else None,
        person_slug=get_person_slug(person.canonical_name)
        if person is not None
        else "",
        person_name=person.canonical_name if person is not None else "",
        snippet=snippet,
        anchor=get_speech_anchor(speech.transcript),
        report_match_count=report_match_count,
        division_count=division_count,
        reading_label=reading_label,
        report_links=report_links,
    )


def _get_websearch_query_to_tsquery_text(
    query: str, session: Session
) -> dict[str, str]:
    websearch_queries = get_report_search_websearch_queries(query)
    if websearch_queries == ():
        return {}
    return CRUDReportSearch(
        session
    ).get_websearch_query_to_tsquery_text_by_websearch_queries(list(websearch_queries))


def _is_phrase_alone(
    report_search_groups: tuple[ReportSearchGroup, ...],
    membership_ids: Optional[list[int]],
) -> bool:
    if membership_ids is not None or len(report_search_groups) != 1:
        return False
    group = report_search_groups[0]
    if group.counted_units != () or group.excluded_units != ():
        return False
    if len(group.required_units) != 1:
        return False
    unit = group.required_units[0]
    return (
        unit.is_paragraph_scoped
        and unit.proximities == ()
        and len(unit.terms) == 1
        and unit.terms[0].is_quoted
        and not unit.terms[0].is_wildcard
    )


# NOTE: a quoted phrase sorted by relevance in a Parliament is read with that Parliament's first and last sitting dates too, because the rum index holds the date and reads only that span, where it walked every match of the phrase's words in rank order to keep the Parliament's; the dates cut no speech, because Parliaments never overlap in date and a speech carries its report's sitting date
def _get_speech_date_range(
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    sort: SearchSort,
    is_phrase_alone: bool,
    session: Session,
) -> _DateRange:
    if parliament_number is None or not is_phrase_alone or sort != SearchSort.RELEVANCE:
        return _DateRange(date_from, date_to)
    first_sitting_date = CRUDReport(session).get_min_sitting_date_by_parliament_number(
        parliament_number
    )
    last_sitting_date = CRUDReport(session).get_max_sitting_date_by_parliament_number(
        parliament_number
    )
    if first_sitting_date is None or last_sitting_date is None:
        return _DateRange(date_from, date_to)
    return _DateRange(
        max(date_from or date.min, first_sitting_date.date()),
        min(date_to or date.max, last_sitting_date.date()),
    )


# NOTE: the quoted phrase of a search with nothing else in it, as Report matches reads one; the words are looked up only when the query holds a quote
def _get_speech_phrase_alone_term(
    query: str,
    membership_ids: Optional[list[int]],
    report_ids: Optional[list[int]],
    session: Session,
) -> Optional[SearchQueryTerm]:
    if report_ids is not None or not is_quote_in_query(query):
        return None
    report_search_groups = get_report_search_groups(
        query, _get_websearch_query_to_tsquery_text(query, session)
    )
    if not _is_phrase_alone(report_search_groups, membership_ids):
        return None
    return report_search_groups[0].required_units[0].terms[0]


# NOTE: a phrase of two indexed words or more is read once, up to 101 matches with the plan's own scans and sorted, and answers from that read when it holds 100 or fewer, so a rare phrase of common words keeps the read it had, where the walk of the rum index took 6.2 s for minister is the minister, 7 matches, oldest first, against 0.2 s, by reading every speech holding minister; the index narrows such a phrase, and cannot narrow a phrase of one indexed word, which Report matches walks without asking and which a read before the walk would only read twice. None sends the search to the walk, or to the read it had
def _get_rare_phrase_speeches(
    phrase_alone_term: Optional[SearchQueryTerm],
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    excluded_report_ids: list[int],
    sort: SearchSort,
    session: Session,
) -> Optional[list[Speech]]:
    if phrase_alone_term is None or get_indexed_word_count(phrase_alone_term) <= 1:
        return None
    first_speeches = CRUDSpeech(
        session
    ).get_all_limited_before_ordering_by_query_filtered(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        excluded_report_ids,
        sort,
        _PHRASE_ALONE_MAX_COUNTED_MATCHES + 1,
    )
    if len(first_speeches) > _PHRASE_ALONE_MAX_COUNTED_MATCHES:
        return None
    return first_speeches


def _get_added_forms(query: str) -> list[AddedFormData]:
    return [
        AddedFormData(
            typed_word=added_form.typed_word,
            added_form=added_form.added_form,
            is_added_form_more_common=added_form.is_added_form_more_common,
        )
        for added_form in get_added_forms(query)
    ]


def search_speeches(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    person_id: Optional[int],
    constituency: Optional[str],
    report_slug: Optional[str],
    act_sso_code: Optional[str],
    ministry_slug: Optional[str],
    asked_by_person_id: Optional[int],
    sort: SearchSort,
    page: int,
    page_size: int,
    matches_per_report: Optional[int],
    session: Session,
) -> SearchSpeechesResponse:
    with hold_search_slot(SearchEndpoint.SPEECHES):
        membership_ids = _get_membership_ids(person_id, constituency, session)
        excluded_report_ids = get_taken_down_report_ids(session)
        report_ids = _get_report_ids(
            report_slug,
            act_sso_code,
            ministry_slug,
            report_type,
            asked_by_person_id,
            excluded_report_ids,
            session,
        )
        phrase_alone_term = _get_speech_phrase_alone_term(
            query, membership_ids, report_ids, session
        )
        rare_phrase_speeches = _get_rare_phrase_speeches(
            phrase_alone_term,
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            excluded_report_ids,
            sort,
            session,
        )
        is_phrase_alone = phrase_alone_term is not None and rare_phrase_speeches is None
        speech_date_range = _get_speech_date_range(
            parliament_number, date_from, date_to, sort, is_phrase_alone, session
        )
        if matches_per_report is None:
            speech_page = _get_speech_page(
                query,
                parliament_number,
                speech_date_range.date_from,
                speech_date_range.date_to,
                report_type,
                membership_ids,
                constituency,
                excluded_report_ids,
                report_ids,
                sort,
                page,
                page_size,
                rare_phrase_speeches,
                is_phrase_alone,
                session,
            )
        else:
            speech_page = _get_speech_page_grouped_by_report(
                query,
                parliament_number,
                speech_date_range.date_from,
                speech_date_range.date_to,
                report_type,
                membership_ids,
                constituency,
                excluded_report_ids,
                report_ids,
                sort,
                page,
                page_size,
                matches_per_report,
                rare_phrase_speeches,
                is_phrase_alone,
                session,
            )
        page_speeches = speech_page.speeches
        if _is_query_without_search_words(query):
            speech_id_to_snippet = {
                speech.id: get_transcript_snippet(strip_markdown(speech.transcript))
                for speech in page_speeches
            }
        else:
            speech_id_to_headline = CRUDSpeech(session).get_id_to_headline_by_ids(
                [speech.id for speech in page_speeches], query
            )
            speech_id_to_snippet = {
                speech_id: strip_markdown(headline)
                for speech_id, headline in speech_id_to_headline.items()
            }
        report_id_to_report = {
            report.id: report
            for report in CRUDReport(session).get_by_ids(
                sorted(
                    {
                        speech.report_id
                        for speech in page_speeches
                        if speech.report_id is not None
                    }
                )
            )
            if not is_report_slug_taken_down(report.report_id)
        }
        report_id_to_speech_match_count = _get_report_id_to_speech_match_count(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            constituency,
            excluded_report_ids,
            sorted(report_id_to_report),
            session,
        )
        membership_id_to_person = get_membership_id_to_person(
            sorted(
                {
                    speech.speaker_id
                    for speech in page_speeches
                    if speech.speaker_id is not None
                }
            ),
            session,
        )
        report_id_to_link_lines = get_report_id_to_link_lines(
            list(report_id_to_report.values()), session
        )
        sprs_report_id_to_division_count = CRUDDivision(
            session
        ).get_sprs_report_id_to_count_by_sprs_report_ids(
            [report.report_id for report in report_id_to_report.values()]
        )
        sprs_report_id_to_reading_label = _get_sprs_report_id_to_reading_label(
            list(report_id_to_report.values()), excluded_report_ids, session
        )
        results = [
            _get_speech_match_data(
                speech,
                report_id_to_report[speech.report_id],
                membership_id_to_person.get(speech.speaker_id),
                speech_id_to_snippet.get(speech.id, ""),
                report_id_to_speech_match_count[speech.report_id],
                report_id_to_link_lines[
                    report_id_to_report[speech.report_id].report_id
                ],
                sprs_report_id_to_division_count.get(
                    report_id_to_report[speech.report_id].report_id, 0
                ),
                sprs_report_id_to_reading_label.get(
                    report_id_to_report[speech.report_id].report_id, ""
                ),
            )
            for speech in page_speeches
            if speech.report_id in report_id_to_report
        ]
        max_counted_matches = _get_max_counted_matches(is_phrase_alone)
        return SearchSpeechesResponse(
            results=results,
            page=page,
            page_size=page_size,
            has_next_page=speech_page.is_next_page_available,
            total_count=min(speech_page.match_count, max_counted_matches),
            is_total_capped=speech_page.match_count > max_counted_matches,
            added_forms=_get_added_forms(query),
        )


def search_reports(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    is_text_available: Optional[bool],
    ministry_slug: Optional[str],
    sort: SearchSort,
    page: int,
    page_size: int,
    session: Session,
) -> SearchReportsResponse:
    with hold_search_slot(SearchEndpoint.REPORTS):
        excluded_report_ids = get_taken_down_report_ids(session)
        ministry_report_ids = (
            None
            if ministry_slug is None
            else _get_ministry_report_ids(
                ministry_slug, report_type, excluded_report_ids, session
            )
        )
        reports = _get_reports(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            is_text_available,
            excluded_report_ids,
            ministry_report_ids,
            sort,
            page_size + 1,
            (page - 1) * page_size,
            session,
        )
        match_count = (
            len(reports)
            if page == 1 and len(reports) <= page_size
            else _get_report_match_count(
                query,
                parliament_number,
                date_from,
                date_to,
                report_type,
                is_text_available,
                excluded_report_ids,
                ministry_report_ids,
                session,
            )
        )
        page_reports = [
            report
            for report in reports[:page_size]
            if not is_report_slug_taken_down(report.report_id)
        ]
        report_ids = [report.id for report in page_reports]
        if query.strip() == "":
            report_id_to_headline = {}
        else:
            report_id_to_headline = CRUDReport(session).get_id_to_title_headline_by_ids(
                report_ids, query
            )
        report_ids_with_text = set(
            CRUDReport(session).get_all_ids_with_text_by_ids(report_ids)
        )
        sprs_report_id_to_division_count = CRUDDivision(
            session
        ).get_sprs_report_id_to_count_by_sprs_report_ids(
            [report.report_id for report in page_reports]
        )
        report_id_to_link_lines = get_report_id_to_link_lines(page_reports, session)
        results = [
            ReportMatchData(
                report_slug=get_report_slug(report.report_id),
                title=report.title,
                subtitle=report.subtitle or "",
                report_type=report.report_type,
                sitting_date=report.sitting_date.date(),
                parliament_number=report.parliament_number,
                is_text_available=report.id in report_ids_with_text,
                snippet=report_id_to_headline.get(report.id, ""),
                division_count=sprs_report_id_to_division_count.get(
                    report.report_id, 0
                ),
                report_links=report_id_to_link_lines[report.report_id],
            )
            for report in page_reports
        ]
        return SearchReportsResponse(
            results=results,
            page=page,
            page_size=page_size,
            has_next_page=len(reports) > page_size and page < MAX_SEARCH_PAGE,
            total_count=min(match_count, _MAX_COUNTED_MATCHES),
            is_total_capped=match_count > _MAX_COUNTED_MATCHES,
            added_forms=_get_added_forms(query),
        )


def _get_report_words_match_ids(
    report_search_groups: tuple[ReportSearchGroup, ...],
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    sort: SearchSort,
    limit: int,
    offset: int,
    session: Session,
) -> ReportMatchIds:
    if sort == SearchSort.RELEVANCE:
        return CRUDReportSearch(
            session
        ).get_all_report_ids_by_report_search_groups_filtered_by_relevance(
            report_search_groups,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            excluded_report_ids,
            report_ids,
            _REPORT_MATCH_TERM_FREQUENCY_SATURATION,
            _REPORT_MATCH_LENGTH_NORMALIZATION,
            _REPORT_MATCH_TITLE_MENTION_BONUS,
            _REPORT_MATCH_MAX_CHARACTER_COUNT,
            _REPORT_MATCH_MAX_PREFILTER_COMBINATION_COUNT,
            limit,
            offset,
        )
    return ReportMatchIds(
        report_ids=CRUDReportSearch(
            session
        ).get_all_report_ids_by_report_search_groups_filtered(
            report_search_groups,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            excluded_report_ids,
            report_ids,
            _REPORT_MATCH_MAX_PREFILTER_COMBINATION_COUNT,
            sort,
            limit,
            offset,
        ),
        match_count=None,
    )


# NOTE: a person is no filter here, because a person's search is not ranked first; a Ministry, Act or asked-by search arrives as its report list
def _is_phrase_search_filtered(
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    report_ids: Optional[list[int]],
) -> bool:
    return any(
        value is not None
        for value in (parliament_number, date_from, date_to, report_type, report_ids)
    )


# NOTE: the read of up to 501 paragraphs knows nothing of a Ministry, Act or asked-by list, so a filtered search whose ranked list is short reads that list's paragraphs only; one statement over a longer list changes plan and reads far more; the check of the rest of a walk picks its read the same way
def _is_paragraph_read_of_listed_reports(
    ranked_report_ids: list[int],
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    report_ids: Optional[list[int]],
) -> bool:
    return (
        _is_phrase_search_filtered(
            parliament_number, date_from, date_to, report_type, report_ids
        )
        and len(ranked_report_ids) <= _PHRASE_MAX_FILTERED_CANDIDATE_COUNT
    )


# NOTE: the check over every paragraph that holds the words, or the candidate check, whichever reads less; both confirm the same reports
def _get_phrase_confirmed_report_ids(
    report_search_groups: tuple[ReportSearchGroup, ...],
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    checked_report_ids: list[int],
    session: Session,
) -> set[int]:
    if _is_paragraph_read_of_listed_reports(
        checked_report_ids,
        parliament_number,
        date_from,
        date_to,
        report_type,
        report_ids,
    ):
        return set(
            CRUDReportSearch(
                session
            ).get_all_report_ids_by_report_ids_and_report_search_unit(
                checked_report_ids, report_search_groups[0].required_units[0]
            )
        )
    return set(
        CRUDReportSearch(session).get_all_report_ids_by_report_search_groups_filtered(
            report_search_groups,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            excluded_report_ids,
            report_ids,
            _REPORT_MATCH_MAX_PREFILTER_COMBINATION_COUNT,
            SearchSort.DATE,
            _MAX_CANDIDATE_REPORT_COUNT,
            0,
        )
    )


# NOTE: the largest batch size below the reports still needed at the hit rate so far and no more than five times the reports checked, else 100, so a low hit rate runs fewer statements and a high one reads no further than batches of 100 would
def _get_growing_batch_report_count(
    wanted_count: int, matching_count: int, position: int
) -> int:
    # NOTE: reports still needed at the hit rate so far, both sides multiplied by the hits
    needed = (wanted_count - matching_count) * position
    return max(
        (
            report_count
            for report_count in _PHRASE_WALK_BATCH_REPORT_COUNTS
            if report_count * matching_count < needed
            and report_count <= _PHRASE_WALK_MAX_BATCH_GROWTH * position
        ),
        default=_PHRASE_WALK_BATCH_REPORT_COUNTS[0],
    )


# NOTE: a batch of a date sorted list runs to the end of its last sitting, so every sitting with a checked report is checked in full; a ranked by relevance list has no sitting date to run on to
def _get_batch_end(
    ranked_report_ids: list[int],
    report_id_to_sitting_date: dict[int, datetime],
    batch_end: int,
) -> int:
    while batch_end < len(ranked_report_ids) and report_id_to_sitting_date.get(
        ranked_report_ids[batch_end], ranked_report_ids[batch_end]
    ) == report_id_to_sitting_date.get(
        ranked_report_ids[batch_end - 1], ranked_report_ids[batch_end - 1]
    ):
        batch_end += 1
    return batch_end


# NOTE: a sitting's reports are in id order in a date sorted list, so the sittings the page touches are put in the order the record prints them before the page is cut
def _get_date_sorted_page(
    matching_report_ids: list[int],
    report_id_to_sitting_date: dict[int, datetime],
    sort: SearchSort,
    limit: int,
    offset: int,
    session: Session,
) -> list[int]:
    page_sitting_dates = {
        report_id_to_sitting_date[report_id]
        for report_id in matching_report_ids[offset : offset + limit]
    }
    if not page_sitting_dates:
        return []
    sitting_report_ids = [
        report_id
        for report_id in matching_report_ids
        if report_id_to_sitting_date[report_id] in page_sitting_dates
    ]
    page_start = offset - matching_report_ids.index(sitting_report_ids[0])
    return CRUDReport(session).get_all_ids_by_ids_in_sitting_date_order(
        sitting_report_ids, sort == SearchSort.OLDEST
    )[page_start : page_start + limit]


def _get_ranked_reports(
    report_search_groups: tuple[ReportSearchGroup, ...],
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    sort: SearchSort,
    session: Session,
) -> _RankedReports:
    if sort == SearchSort.RELEVANCE:
        return _RankedReports(
            report_ids=_get_report_words_match_ids(
                report_search_groups,
                parliament_number,
                date_from,
                date_to,
                report_type,
                membership_ids,
                excluded_report_ids,
                report_ids,
                sort,
                _MAX_CANDIDATE_REPORT_COUNT,
                0,
                session,
            ).report_ids,
            report_id_to_sitting_date={},
        )
    report_id_to_sitting_date = CRUDReportSearch(
        session
    ).get_report_id_to_sitting_date_by_report_search_groups_filtered(
        report_search_groups,
        parliament_number,
        date_from,
        date_to,
        report_type,
        membership_ids,
        excluded_report_ids,
        report_ids,
        _REPORT_MATCH_MAX_PREFILTER_COMBINATION_COUNT,
        sort,
    )
    return _RankedReports(
        report_ids=list(report_id_to_sitting_date),
        report_id_to_sitting_date=report_id_to_sitting_date,
    )


def _get_ranked_page(
    matched: ReportMatchIds,
    report_id_to_sitting_date: dict[int, datetime],
    sort: SearchSort,
    limit: int,
    offset: int,
    session: Session,
) -> ReportMatchIds:
    if sort == SearchSort.RELEVANCE:
        return replace(matched, report_ids=matched.report_ids[offset : offset + limit])
    return replace(
        matched,
        report_ids=_get_date_sorted_page(
            matched.report_ids,
            report_id_to_sitting_date,
            sort,
            limit,
            offset,
            session,
        ),
    )


def _get_phrase_count_cap(limit: int, offset: int) -> int:
    return min(
        ceil((offset + limit - 1) / _PHRASE_COUNT_STEP) * _PHRASE_COUNT_STEP,
        _MAX_COUNTED_MATCHES,
    )


# NOTE: walks the ranked list in batches until the page is full and the count reaches the first hundred at or above the page's last report, plus one; a list that runs out first gives the exact count. When the paragraph index holds every word of the phrase, one check over every paragraph is quick, so the walk goes 100 at a time and hands the rest to that check once the reports checked so far, scaled up to the number wanted, pass _PHRASE_WALK_MAX_REPORT_COUNT; with a stop word in the phrase that check can outlast the statement timeout, so the batches grow instead
def _get_phrase_walk_match_ids(
    report_search_groups: tuple[ReportSearchGroup, ...],
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    ranked_report_ids: list[int],
    report_id_to_sitting_date: dict[int, datetime],
    limit: int,
    offset: int,
    session: Session,
) -> ReportMatchIds:
    count_cap = _get_phrase_count_cap(limit, offset)
    wanted_count = max(offset + limit, count_cap + 1)
    unit = report_search_groups[0].required_units[0]
    is_every_word_indexed = not is_stop_word_in_term(unit.terms[0])
    matching_report_ids: list[int] = []
    position = 0
    while len(matching_report_ids) < wanted_count and position < len(ranked_report_ids):
        is_rest_checked = (
            is_every_word_indexed
            and position * wanted_count
            > len(matching_report_ids) * _PHRASE_WALK_MAX_REPORT_COUNT
        )
        if is_rest_checked:
            checked_report_ids = ranked_report_ids[position:]
            confirmed_report_ids = _get_phrase_confirmed_report_ids(
                report_search_groups,
                parliament_number,
                date_from,
                date_to,
                report_type,
                membership_ids,
                excluded_report_ids,
                report_ids,
                checked_report_ids,
                session,
            )
        else:
            batch_report_count = (
                _PHRASE_WALK_BATCH_REPORT_COUNTS[0]
                if is_every_word_indexed
                else _get_growing_batch_report_count(
                    wanted_count, len(matching_report_ids), position
                )
            )
            checked_report_ids = ranked_report_ids[
                position : _get_batch_end(
                    ranked_report_ids,
                    report_id_to_sitting_date,
                    position + batch_report_count,
                )
            ]
            confirmed_report_ids = set(
                CRUDReportSearch(
                    session
                ).get_all_report_ids_by_report_ids_and_report_search_unit(
                    checked_report_ids, unit
                )
            )
        matching_report_ids.extend(
            report_id
            for report_id in checked_report_ids
            if report_id in confirmed_report_ids
        )
        position += len(checked_report_ids)
    return ReportMatchIds(
        report_ids=matching_report_ids,
        match_count=min(len(matching_report_ids), count_cap + 1),
        count_cap=count_cap,
    )


# NOTE: a report whose bits for a word of the phrase lack what the phrase puts beside that word cannot hold the phrase, so it is dropped before any paragraph is read; the bits are kept in report_search_word_mask for the lexemes of 3,000 reports or more, and only for a phrase of plain ASCII words
def _get_report_ids_that_may_hold_phrase(
    unit_words: tuple[str, ...], ranked_report_ids: list[int], session: Session
) -> list[int]:
    if not is_phrase_masked(unit_words):
        return ranked_report_ids
    report_ids_without_phrase = set(
        CRUDReportSearchWordMask(
            session
        ).get_all_report_ids_by_report_ids_and_phrase_word_masks_not_matching(
            ranked_report_ids, get_phrase_word_masks(unit_words)
        )
    )
    return [
        report_id
        for report_id in ranked_report_ids
        if report_id not in report_ids_without_phrase
    ]


# NOTE: a phrase alone scores the same whether or not its wording is checked, so the reports are ranked first and the wording is checked after; a phrase in 1,000 reports or fewer, or in 500 paragraphs or fewer where that is asked, is checked in full and counted exactly, and any other is walked down the ranking only as far as the page and the count need; None sends a search that is not one phrase to the full check
def _get_phrase_rank_first_match_ids(
    report_search_groups: tuple[ReportSearchGroup, ...],
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    sort: SearchSort,
    limit: int,
    offset: int,
    session: Session,
) -> Optional[ReportMatchIds]:
    if not _is_phrase_alone(report_search_groups, membership_ids):
        return None
    ranking_groups = tuple(
        replace(group, is_required_wording_check_skipped=True)
        for group in report_search_groups
    )
    ranked_reports = _get_ranked_reports(
        ranking_groups,
        parliament_number,
        date_from,
        date_to,
        report_type,
        membership_ids,
        excluded_report_ids,
        report_ids,
        sort,
        session,
    )
    unit = report_search_groups[0].required_units[0]
    ranked_report_ids = _get_report_ids_that_may_hold_phrase(
        unit.terms[0].words, ranked_reports.report_ids, session
    )
    report_id_to_sitting_date = {
        report_id: ranked_reports.report_id_to_sitting_date[report_id]
        for report_id in ranked_report_ids
        if report_id in ranked_reports.report_id_to_sitting_date
    }
    confirmed_report_ids = None
    if len(ranked_report_ids) <= _MAX_COUNTED_MATCHES:
        confirmed_report_ids = CRUDReportSearch(
            session
        ).get_all_report_ids_by_report_ids_and_report_search_unit(
            ranked_report_ids, unit
        )
    # NOTE: with one indexed word the index cannot narrow the phrase, so with no filter the question of 500 paragraphs would check the text of every paragraph holding that word; such a search is walked, however few paragraphs hold the phrase. A filter keeps the question, which its reports keep cheap
    elif get_indexed_word_count(unit.terms[0]) > 1 or _is_phrase_search_filtered(
        parliament_number, date_from, date_to, report_type, report_ids
    ):
        confirmed_report_ids = CRUDReportSearch(
            session
        ).get_all_report_ids_by_report_ids_and_report_search_unit_if_few_paragraphs(
            ranked_report_ids,
            unit,
            parliament_number,
            date_from,
            date_to,
            report_type,
            _PHRASE_MAX_PARAGRAPH_COUNT,
            _is_paragraph_read_of_listed_reports(
                ranked_report_ids,
                parliament_number,
                date_from,
                date_to,
                report_type,
                report_ids,
            ),
        )
    if confirmed_report_ids is None:
        matched = _get_phrase_walk_match_ids(
            report_search_groups,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            excluded_report_ids,
            report_ids,
            ranked_report_ids,
            report_id_to_sitting_date,
            limit,
            offset,
            session,
        )
    else:
        confirmed = set(confirmed_report_ids)
        matching_report_ids = [
            report_id for report_id in ranked_report_ids if report_id in confirmed
        ]
        matched = ReportMatchIds(
            report_ids=matching_report_ids,
            match_count=min(len(matching_report_ids), _MAX_COUNTED_MATCHES + 1),
        )
    return _get_ranked_page(
        matched, report_id_to_sitting_date, sort, limit, offset, session
    )


def _is_stop_word_phrase(unit: ReportSearchUnit) -> bool:
    return (
        unit.proximities == ()
        and len(unit.terms) == 1
        and unit.terms[0].is_quoted
        and is_stop_word_in_term(unit.terms[0])
    )


def _get_report_ids_without_phrases(
    phrase_units: list[ReportSearchUnit], report_ids: list[int], session: Session
) -> list[int]:
    for unit in phrase_units:
        report_ids_with_phrase = set(
            CRUDReportSearch(
                session
            ).get_all_report_ids_by_report_ids_and_report_search_unit(
                _get_report_ids_that_may_hold_phrase(
                    unit.terms[0].words, report_ids, session
                ),
                unit,
            )
        )
        report_ids = [
            report_id
            for report_id in report_ids
            if report_id not in report_ids_with_phrase
        ]
    return report_ids


def _get_excluded_phrase_walk_match_ids(
    phrase_units: list[ReportSearchUnit],
    ranked_reports: _RankedReports,
    limit: int,
    offset: int,
    session: Session,
) -> ReportMatchIds:
    count_cap = _get_phrase_count_cap(limit, offset)
    wanted_count = max(offset + limit, count_cap + 1)
    ranked_report_ids = ranked_reports.report_ids
    matching_report_ids: list[int] = []
    position = 0
    while len(matching_report_ids) < wanted_count and position < len(ranked_report_ids):
        batch_report_count = _get_growing_batch_report_count(
            wanted_count, len(matching_report_ids), position
        )
        batch_report_ids = ranked_report_ids[
            position : _get_batch_end(
                ranked_report_ids,
                ranked_reports.report_id_to_sitting_date,
                position + batch_report_count,
            )
        ]
        position += len(batch_report_ids)
        matching_report_ids.extend(
            _get_report_ids_without_phrases(phrase_units, batch_report_ids, session)
        )
    return ReportMatchIds(
        report_ids=matching_report_ids,
        match_count=min(len(matching_report_ids), count_cap + 1),
        count_cap=count_cap,
    )


# NOTE: the paragraph index leaves stop words out, so a full check for a left-out phrase such as "the minister" reads the text of every paragraph that holds "minister" and outlasts the statement timeout; the reports are ranked without the phrase instead, and checked for it after; 1,000 reports or fewer are checked in full and counted exactly, and a longer list is walked down only as far as the page and the count need
def _get_excluded_phrase_rank_first_match_ids(
    report_search_groups: tuple[ReportSearchGroup, ...],
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    sort: SearchSort,
    limit: int,
    offset: int,
    session: Session,
) -> Optional[ReportMatchIds]:
    # NOTE: a phrase that only one side of an OR leaves out can still be in a report the other side finds
    phrase_units = [
        unit
        for unit in report_search_groups[0].excluded_units
        if _is_stop_word_phrase(unit)
        and all(unit in group.excluded_units for group in report_search_groups)
    ]
    if phrase_units == []:
        return None
    ranking_groups = tuple(
        replace(
            group,
            excluded_units=tuple(
                unit for unit in group.excluded_units if unit not in phrase_units
            ),
        )
        for group in report_search_groups
    )
    ranked_reports = _get_ranked_reports(
        ranking_groups,
        parliament_number,
        date_from,
        date_to,
        report_type,
        membership_ids,
        excluded_report_ids,
        report_ids,
        sort,
        session,
    )
    if len(ranked_reports.report_ids) <= _MAX_COUNTED_MATCHES:
        matching_report_ids = _get_report_ids_without_phrases(
            phrase_units, ranked_reports.report_ids, session
        )
        matched = ReportMatchIds(
            report_ids=matching_report_ids, match_count=len(matching_report_ids)
        )
    else:
        matched = _get_excluded_phrase_walk_match_ids(
            phrase_units, ranked_reports, limit, offset, session
        )
    return _get_ranked_page(
        matched,
        ranked_reports.report_id_to_sitting_date,
        sort,
        limit,
        offset,
        session,
    )


def _get_report_words_match_count(
    report_search_groups: tuple[ReportSearchGroup, ...],
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    session: Session,
) -> int:
    return CRUDReportSearch(session).get_count_by_report_search_groups_filtered(
        report_search_groups,
        parliament_number,
        date_from,
        date_to,
        report_type,
        membership_ids,
        excluded_report_ids,
        report_ids,
        _REPORT_MATCH_MAX_PREFILTER_COMBINATION_COUNT,
        _MAX_COUNTED_MATCHES + 1,
    )


def _get_report_words_match(
    report: Report,
    most_found_speech: Optional[Speech],
    title_headline: str,
    speech_id_to_headline: dict[int, str],
    is_text_available: bool,
    division_count: int,
    reading_label: str,
    report_links: list[ReportLinkLineData],
) -> ReportWordsMatchData:
    return ReportWordsMatchData(
        report_slug=get_report_slug(report.report_id),
        title=report.title,
        subtitle=report.subtitle or "",
        report_type=report.report_type,
        sitting_date=report.sitting_date.date(),
        parliament_number=report.parliament_number,
        is_text_available=is_text_available,
        snippet=title_headline,
        division_count=division_count,
        reading_label=reading_label,
        speech_ordinal=None if most_found_speech is None else most_found_speech.ordinal,
        speaker_label=""
        if most_found_speech is None
        else most_found_speech.speaker or "",
        speech_snippet=""
        if most_found_speech is None
        else strip_markdown(speech_id_to_headline[most_found_speech.id]),
        report_links=report_links,
    )


def _get_report_words_match_data(
    query: str,
    page_reports: list[Report],
    report_search_groups: tuple[ReportSearchGroup, ...],
    membership_ids: Optional[list[int]],
    excluded_report_ids: list[int],
    session: Session,
) -> list[ReportWordsMatchData]:
    report_ids = sorted(report.id for report in page_reports)
    if query.strip() == "":
        report_id_to_headline = {}
    else:
        report_id_to_headline = CRUDReport(session).get_id_to_title_headline_by_ids(
            report_ids, query
        )
    report_ids_with_text = set(
        CRUDReport(session).get_all_ids_with_text_by_ids(report_ids)
    )
    sprs_report_id_to_division_count = CRUDDivision(
        session
    ).get_sprs_report_id_to_count_by_sprs_report_ids(
        [report.report_id for report in page_reports]
    )
    found_units = tuple(
        dict.fromkeys(
            unit for group in report_search_groups for unit in group.positive_units
        )
    )
    if found_units == ():
        most_found_speeches = []
        speech_id_to_headline = {}
    else:
        most_found_speeches = CRUDSpeech(
            session
        ).get_all_most_found_by_report_ids_and_report_search_units_filtered(
            report_ids, found_units, membership_ids
        )
        speech_id_to_headline = CRUDSpeech(session).get_id_to_any_word_headline_by_ids(
            [speech.id for speech in most_found_speeches], query
        )
    report_id_to_most_found_speech = {
        speech.report_id: speech for speech in most_found_speeches
    }
    report_id_to_link_lines = get_report_id_to_link_lines(page_reports, session)
    sprs_report_id_to_reading_label = _get_sprs_report_id_to_reading_label(
        page_reports, excluded_report_ids, session
    )
    return [
        _get_report_words_match(
            report,
            report_id_to_most_found_speech.get(report.id),
            report_id_to_headline.get(report.id, ""),
            speech_id_to_headline,
            report.id in report_ids_with_text,
            sprs_report_id_to_division_count.get(report.report_id, 0),
            sprs_report_id_to_reading_label.get(report.report_id, ""),
            report_id_to_link_lines[report.report_id],
        )
        for report in page_reports
    ]


def _get_report_match_ids(
    report_search_groups: tuple[ReportSearchGroup, ...],
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    sort: SearchSort,
    limit: int,
    offset: int,
    session: Session,
) -> ReportMatchIds:
    phrase_matched = _get_phrase_rank_first_match_ids(
        report_search_groups,
        parliament_number,
        date_from,
        date_to,
        report_type,
        membership_ids,
        excluded_report_ids,
        report_ids,
        sort,
        limit,
        offset,
        session,
    )
    if phrase_matched is not None:
        return phrase_matched
    excluded_phrase_matched = _get_excluded_phrase_rank_first_match_ids(
        report_search_groups,
        parliament_number,
        date_from,
        date_to,
        report_type,
        membership_ids,
        excluded_report_ids,
        report_ids,
        sort,
        limit,
        offset,
        session,
    )
    if excluded_phrase_matched is not None:
        return excluded_phrase_matched
    return _get_report_words_match_ids(
        report_search_groups,
        parliament_number,
        date_from,
        date_to,
        report_type,
        membership_ids,
        excluded_report_ids,
        report_ids,
        sort,
        limit,
        offset,
        session,
    )


def search_report_matches(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    person_id: Optional[int],
    act_sso_code: Optional[str],
    ministry_slug: Optional[str],
    asked_by_person_id: Optional[int],
    sort: SearchSort,
    page: int,
    page_size: int,
    session: Session,
) -> SearchReportMatchesResponse:
    with hold_search_slot(SearchEndpoint.REPORT_MATCHES):
        membership_ids = _get_membership_ids(person_id, None, session)
        excluded_report_ids = get_taken_down_report_ids(session)
        report_ids = _get_report_ids(
            None,
            act_sso_code,
            ministry_slug,
            report_type,
            asked_by_person_id,
            excluded_report_ids,
            session,
        )
        report_search_groups = get_report_search_groups(
            query, _get_websearch_query_to_tsquery_text(query, session)
        )
        # NOTE: words that are all stop words leave no group, and find nothing as paragraph search finds nothing
        if report_search_groups == ():
            return SearchReportMatchesResponse(
                results=[],
                page=page,
                page_size=page_size,
                has_next_page=False,
                total_count=0,
                is_total_capped=False,
                added_forms=[],
            )
        matched = _get_report_match_ids(
            report_search_groups,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            excluded_report_ids,
            report_ids,
            sort,
            page_size + 1,
            (page - 1) * page_size,
            session,
        )
        matched_report_ids = matched.report_ids
        count_cap = matched.count_cap or _MAX_COUNTED_MATCHES
        if matched.match_count is not None:
            match_count = matched.match_count
        elif page == 1 and len(matched_report_ids) <= page_size:
            match_count = len(matched_report_ids)
        else:
            match_count = _get_report_words_match_count(
                report_search_groups,
                parliament_number,
                date_from,
                date_to,
                report_type,
                membership_ids,
                excluded_report_ids,
                report_ids,
                session,
            )
        page_report_ids = matched_report_ids[:page_size]
        id_to_report = {
            report.id: report
            for report in CRUDReport(session).get_by_ids(page_report_ids)
            if not is_report_slug_taken_down(report.report_id)
        }
        page_reports = [
            id_to_report[report_id]
            for report_id in page_report_ids
            if report_id in id_to_report
        ]
        results = _get_report_words_match_data(
            query,
            page_reports,
            report_search_groups,
            membership_ids,
            excluded_report_ids,
            session,
        )
        return SearchReportMatchesResponse(
            results=results,
            page=page,
            page_size=page_size,
            has_next_page=len(matched_report_ids) > page_size
            and page < MAX_SEARCH_PAGE,
            total_count=min(match_count, count_cap),
            is_total_capped=match_count > count_cap,
            added_forms=_get_added_forms(query),
        )


def search_divisions(query: str, session: Session) -> SearchDivisionsResponse:
    with hold_search_slot(SearchEndpoint.DIVISIONS):
        report_ids = sorted(
            {
                *CRUDDivision(session).get_all_report_ids(),
                *CRUDRecordedDissent(session).get_all_report_ids(),
            }
        )
        report_search_groups = get_report_search_groups(
            query, _get_websearch_query_to_tsquery_text(query, session)
        )
        # NOTE: words that are all stop words leave no group, and find nothing as report search finds nothing
        if report_search_groups == ():
            return SearchDivisionsResponse(report_slugs=[], added_forms=[])
        matched = _get_report_match_ids(
            report_search_groups,
            None,
            None,
            None,
            None,
            None,
            get_taken_down_report_ids(session),
            report_ids,
            SearchSort.DATE,
            len(report_ids),
            0,
            session,
        )
        return SearchDivisionsResponse(
            report_slugs=[
                get_report_slug(report.report_id)
                for report in CRUDReport(session).get_by_ids(matched.report_ids)
                if not is_report_slug_taken_down(report.report_id)
            ],
            added_forms=_get_added_forms(query),
        )


def _is_word_held(
    websearch_queries: tuple[str, ...],
    websearch_query_to_tsquery_text: dict[str, str],
    held_lexemes: set[str],
) -> bool:
    return any(
        held_lexemes.issuperset(
            get_tsquery_lexemes(websearch_query_to_tsquery_text[websearch_query])
        )
        for websearch_query in websearch_queries
    )


def _get_absent_typed_words(query: str, session: Session) -> list[str]:
    typed_word_to_websearch_queries = get_plain_word_to_websearch_queries(query)
    websearch_query_to_tsquery_text = CRUDReportSearch(
        session
    ).get_websearch_query_to_tsquery_text_by_websearch_queries(
        [
            websearch_query
            for websearch_queries in typed_word_to_websearch_queries.values()
            for websearch_query in websearch_queries
        ]
    )
    held_lexemes = set(
        CRUDReportSearchWord(session).get_all_lexemes_by_lexemes(
            tuple(
                lexeme
                for tsquery_text in websearch_query_to_tsquery_text.values()
                for lexeme in get_tsquery_lexemes(tsquery_text)
            )
        )
    )
    return [
        typed_word
        for typed_word, websearch_queries in typed_word_to_websearch_queries.items()
        if not _is_word_held(
            websearch_queries, websearch_query_to_tsquery_text, held_lexemes
        )
    ]


def search_absent_words(query: str, session: Session) -> SearchAbsentWordsResponse:
    with hold_search_slot(SearchEndpoint.ABSENT_WORDS):
        typed_word_to_candidates = {
            typed_word: get_suggestion_candidates(typed_word)
            for typed_word in _get_absent_typed_words(query, session)
        }
        word_to_report_count = CRUDReportSearchWildcardWord(
            session
        ).get_word_to_report_count_by_words(
            [
                word
                for typed_word, candidates in typed_word_to_candidates.items()
                for word in (typed_word.lower(), *candidates)
            ]
        )
        return SearchAbsentWordsResponse(
            absent_words=[
                AbsentWordData(
                    typed_word=typed_word,
                    suggested_word=get_suggested_word(candidates, word_to_report_count),
                )
                for typed_word, candidates in typed_word_to_candidates.items()
                # NOTE: the search index files a web address such as GreenGov.SG or www.nea.gov.sg whole, so only the list of printed words knows that a report holds "greengov", and nothing tells whether one holds "nea.gov.sg"
                if "." not in typed_word
                and typed_word.lower() not in word_to_report_count
            ]
        )
