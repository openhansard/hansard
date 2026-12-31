from datetime import date, datetime, time
from functools import reduce
from typing import Optional

from sqlalchemy import (
    ARRAY,
    ColumnElement,
    Date,
    Float,
    Integer,
    Select,
    Text,
    and_,
    cast,
    extract,
    func,
    literal,
    or_,
)
from sqlalchemy.dialects.postgresql import array
from sqlalchemy.orm import aliased, defer
from sqlmodel import Session, col, select

from crud.report import get_report_type_filter
from database.attendance import Attendance
from database.report import Report
from database.sitting import Sitting
from database.speech import Speech
from enums import SearchReportType, SearchSort, SpeechKind
from utils.location_name import get_folded_location_name
from utils.postgres_regexp import ALL_MATCHES_FLAG, CASE_INSENSITIVE_FLAG
from utils.search_query import (
    ReportSearchUnit,
    SearchQueryTerm,
    get_pattern_marked_terms,
    get_search_query_groups,
    is_checked_spelling_in_query,
    is_distance_checked_in_query,
    is_hyphenated_word_in_query,
    is_phrase_spelling_in_query,
    is_quote_or_punctuated_word_in_query,
    is_quoted_or_query,
    is_wildcard_word_in_query,
)
from utils.sitting_date import ONE_DAY, SITTING_DATE_FORMAT
from utils.text_search import (
    HEADLINE_OPTIONS,
    TEXT_SEARCH_CONFIGURATION,
    get_all_matches_marked_text,
    get_any_marked_term_filter,
    get_any_word_headline,
    get_excluded_words_filters,
    get_headline,
    get_match_filter,
    get_rank_tsquery,
    get_report_search_any_unit_tsquery,
    get_report_search_unit_paragraph_filters,
    get_unquoted_words_marked_text,
)
from utils.whole_sentence_headline import (
    get_id_to_first_match_sentence,
    get_id_to_matching_sentences_headline,
    get_id_to_quoted_term_headline,
    get_id_to_whole_sentence_headline,
    get_sentence_headline_statement,
)

_BEFORE_FIRST_SITTING = datetime(1900, 1, 1)
_AFTER_LAST_SITTING = datetime(2100, 1, 1)
_NO_SPEAKER_LABEL = ""
_MAX_SITTING_YEARS = 40
_FIRST_PARLIAMENT_YEAR = 1965
_SCANS_THAT_IGNORE_INDEX_ORDER = ("enable_bitmapscan", "enable_seqscan")


def _get_report_filters(
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
) -> list[ColumnElement]:
    filters = []
    if parliament_number is not None:
        filters.append(Report.parliament_number == parliament_number)
    if date_from is not None:
        filters.append(Report.sitting_date >= date_from)
    if date_to is not None:
        filters.append(Report.sitting_date < date_to + ONE_DAY)
    if report_type is not None:
        filters.append(get_report_type_filter(col(Report.report_type), report_type))
    if excluded_report_ids:
        filters.append(Speech.report_id.not_in(excluded_report_ids))
    if report_ids is not None:
        filters.append(Speech.report_id.in_(report_ids))
    return filters


def _is_report_filtered(
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
) -> bool:
    return (
        parliament_number is not None
        or date_from is not None
        or date_to is not None
        or report_type is not None
    )


def _get_parliament_sitting_date_filters(
    parliament_number: int,
) -> list[ColumnElement]:
    parliament_report = aliased(Report)
    parliament_filter = parliament_report.parliament_number == parliament_number
    first_sitting_date = select(func.min(parliament_report.sitting_date)).where(
        parliament_filter
    )
    last_sitting_date = select(func.max(parliament_report.sitting_date)).where(
        parliament_filter
    )
    return [
        Speech.sitting_date >= first_sitting_date.scalar_subquery(),
        Speech.sitting_date <= last_sitting_date.scalar_subquery(),
    ]


def _get_sitting_year_filter(first_year: int, last_year: int) -> ColumnElement:
    # NOTE: written as ix_speech_transcript_tsv_rum declares its third column, or the index cannot take it as a condition
    sitting_year = cast(extract("year", col(Speech.sitting_date)), Integer)
    return array([sitting_year]).overlap(list(range(first_year, last_year + 1)))


def get_speech_report_filters(
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
) -> list[ColumnElement]:
    # NOTE: a report's Parliament, dates and type, read from the speech's own columns, so a paragraph search skips the paragraphs outside them; a Parliament becomes the span of its sitting dates, which keeps all its reports
    filters = _get_speech_date_and_type_filters(date_from, date_to, report_type)
    if parliament_number is not None:
        filters.extend(_get_parliament_sitting_date_filters(parliament_number))
    return filters


def _get_location_name_filters(
    location_name: Optional[str], membership_ids: Optional[list[int]]
) -> list[ColumnElement]:
    if location_name is None:
        return []
    sitting_date = func.to_date(Sitting.sitting_date, SITTING_DATE_FORMAT, type_=Date)
    span_filters = [
        get_folded_location_name(Attendance.location_name)
        == get_folded_location_name(literal(location_name))
    ]
    if membership_ids is not None:
        span_filters.append(Attendance.speaker_id.in_(membership_ids))
    # NOTE: a Membership spans a whole Parliament, and some sat for two seats within one, so a speech counts only between the first and last sitting its Membership attended for the location
    # NOTE: limited to the search's Memberships, though the speech filter already is, so the index on attendance.speaker_id serves it instead of folding every attendance row's seat name; materialized, because inlined the planner misjudged a phrase's matches and read the spans again for each speech
    membership_spans_at_location = (
        select(
            Attendance.speaker_id,
            func.min(sitting_date).label("first_sitting_date"),
            func.max(sitting_date).label("last_sitting_date"),
        )
        .join(Sitting, Sitting.id == Attendance.sitting_id)
        .where(*span_filters)
        .group_by(Attendance.speaker_id)
        .cte("membership_span_at_location")
        .prefix_with("MATERIALIZED")
    )
    return [
        select(membership_spans_at_location.c.speaker_id)
        .where(membership_spans_at_location.c.speaker_id == Speech.speaker_id)
        .where(Speech.sitting_date >= membership_spans_at_location.c.first_sitting_date)
        .where(
            Speech.sitting_date
            < membership_spans_at_location.c.last_sitting_date + ONE_DAY
        )
        .exists()
    ]


def _get_excluded_speaker_filters(
    excluded_speaker_patterns: tuple[str, ...],
) -> list[ColumnElement]:
    if excluded_speaker_patterns == ():
        return []
    # NOTE: a label is excluded only when it matches every pattern, and Postgres stops at the first pattern a label fails, so a cheap pattern first spares most labels the costly one
    return [
        or_(
            *[
                ~Speech.speaker.regexp_match(excluded_speaker_pattern)
                for excluded_speaker_pattern in excluded_speaker_patterns
            ]
        )
    ]


def _get_midnight(day: date) -> datetime:
    return datetime.combine(day, time.min)


def _get_speech_date_and_type_filters(
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
) -> list[ColumnElement]:
    # NOTE: dates filter on the speech's own sitting date as midnight timestamps, because a date parameter makes Postgres compare the timestamp column with a date, which the rum index on transcript_tsv and sitting_date cannot take as an index condition
    filters = []
    if date_from is not None:
        filters.append(Speech.sitting_date >= _get_midnight(date_from))
    if date_to is not None:
        filters.append(Speech.sitting_date < _get_midnight(date_to + ONE_DAY))
    if report_type is not None:
        filters.append(get_report_type_filter(col(Speech.report_type), report_type))
    return filters


# NOTE: a wildcard word is matched with @@@ (utils/text_search.py), which no rum index serves, so a date on the speech made Postgres read the whole rum date index for the date alone, about 0.8 s a statement; the report holds the same date and has plain indexes
def _is_dated_by_report(
    query: str, date_from: Optional[date], date_to: Optional[date]
) -> bool:
    return (date_from is not None or date_to is not None) and is_wildcard_word_in_query(
        query
    )


def _get_query_filters(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    location_name: Optional[str],
    excluded_speaker_patterns: tuple[str, ...],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
) -> list[ColumnElement]:
    filters = [get_match_filter(query, Speech.transcript_tsv, Speech.transcript)]
    if parliament_number is not None:
        filters.append(Report.parliament_number == parliament_number)
    if _is_dated_by_report(query, date_from, date_to):
        filters.extend(
            _get_report_filters(None, date_from, date_to, report_type, [], None)
        )
    else:
        filters.extend(
            _get_speech_date_and_type_filters(date_from, date_to, report_type)
        )
    if membership_ids is not None:
        filters.append(Speech.speaker_id.in_(membership_ids))
    filters.extend(_get_location_name_filters(location_name, membership_ids))
    filters.extend(_get_excluded_speaker_filters(excluded_speaker_patterns))
    if excluded_report_ids:
        filters.append(Speech.report_id.not_in(excluded_report_ids))
    if report_ids is not None:
        filters.append(Speech.report_id.in_(report_ids))
    return filters


def _get_relevance_distance(
    tsquery: ColumnElement, is_ranked_after_filtering: bool
) -> ColumnElement:
    distance = Speech.transcript_tsv.op("<=>", return_type=Float)(tsquery)
    if is_ranked_after_filtering:
        # NOTE: adding zero hides the order from the rum index, so a member's speeches, a search inside a report list, a quoted OR search, a date range with quotes or punctuation inside a word, or a report type with a hyphenated word are matched first and only those matches are ranked
        return distance + 0
    return distance


def _get_browse_ordering(
    sort: SearchSort, sitting_date: ColumnElement
) -> list[ColumnElement]:
    if sort == SearchSort.OLDEST:
        return [sitting_date.asc(), Speech.id]
    return [sitting_date.desc(), Speech.id]


def _get_speech_ordering(
    sort: SearchSort,
    tsquery: ColumnElement,
    is_ranked_after_filtering: bool,
    is_date_index_ordered: bool,
) -> list[ColumnElement]:
    if sort == SearchSort.RELEVANCE:
        return [
            _get_relevance_distance(tsquery, is_ranked_after_filtering),
            Speech.sitting_date.desc(),
            Speech.id,
        ]
    if not is_date_index_ordered:
        # NOTE: a member's or a report's matches are few, so sorting them beats walking the rum index until twenty of them turn up
        return _get_browse_ordering(sort, Speech.sitting_date)
    # NOTE: a distance from a fixed date, because the rum index on transcript_tsv and sitting_date returns matches in that order
    if sort == SearchSort.OLDEST:
        return [
            Speech.sitting_date.op("|=>", return_type=Float)(_BEFORE_FIRST_SITTING),
            Speech.id,
        ]
    return [
        Speech.sitting_date.op("<=|", return_type=Float)(_AFTER_LAST_SITTING),
        Speech.id,
    ]


def _get_with_report_required(statement: Select, is_report_filtered: bool) -> Select:
    if is_report_filtered:
        return statement.join(Report, Report.id == Speech.report_id)
    # NOTE: no join, because with no filter on report the join only checks that the speech has a report, and speech.report_id is a foreign key to it
    return statement.where(Speech.report_id.is_not(None))


class CRUDSpeech:
    def __init__(self, session: Session):
        self.session = session

    def _set_scans_that_ignore_index_order(self, is_allowed: bool) -> None:
        for scan_setting in _SCANS_THAT_IGNORE_INDEX_ORDER:
            self.session.exec(
                select(
                    func.set_config(scan_setting, "on" if is_allowed else "off", True)
                )
            ).one()

    # NOTE: with bitmap and sequential scans off for this statement only, Postgres walks the rum index in the order the page shows and stops once the page is full, where a bitmap scan collects every speech holding the words, reads each one to test the wording, then sorts; set_config's third argument makes the setting last to the end of the transaction, so it is put back right after, and a failed statement rolls it back with the transaction
    def _get_all_walking_index(self, statement: Select) -> list[Speech]:
        self._set_scans_that_ignore_index_order(False)
        speeches = list(self.session.execute(statement).scalars().all())
        self._set_scans_that_ignore_index_order(True)
        return speeches

    def get_all_by_report_id(self, report_id: int) -> list[Speech]:
        statement = (
            select(Speech).where(Speech.report_id == report_id).order_by(Speech.ordinal)
        )
        return list(self.session.exec(statement).all())

    def get_all_by_report_ids(self, report_ids: list[int]) -> list[Speech]:
        statement = (
            select(Speech)
            .where(col(Speech.report_id).in_(report_ids))
            .order_by(col(Speech.report_id), col(Speech.ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_all_report_ids_by_report_ids_with_short_transcript_matching(
        self, report_ids: list[int], max_length: int, transcript_pattern: str
    ) -> list[Optional[int]]:
        statement = (
            select(Speech.report_id)
            .where(col(Speech.report_id).in_(report_ids))
            .where(func.char_length(col(Speech.transcript)) < max_length)
            .where(col(Speech.transcript).regexp_match(transcript_pattern, flags="i"))
            .distinct()
        )
        return list(self.session.exec(statement).all())

    def get_all_by_report_ids_with_transcript_matching(
        self, report_ids: list[int], transcript_pattern: str
    ) -> list[Speech]:
        statement = (
            select(Speech)
            .where(col(Speech.report_id).in_(report_ids))
            .where(col(Speech.transcript).regexp_match(transcript_pattern, flags="i"))
            .order_by(col(Speech.report_id), col(Speech.ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_report_ids_and_membership_ids_and_kind(
        self, report_ids: list[int], membership_ids: list[int], kind: SpeechKind
    ) -> list[Speech]:
        statement = (
            select(Speech)
            .options(defer(col(Speech.transcript)))  # type: ignore[arg-type]
            .where(col(Speech.report_id).in_(report_ids))
            .where(col(Speech.speaker_id).in_(membership_ids))
            .where(Speech.kind == kind)
            .order_by(col(Speech.report_id), col(Speech.ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_all_first_by_report_ids_excluding_speaker_pattern(
        self, report_ids: list[int], excluded_speaker_pattern: str
    ) -> list[Speech]:
        statement = (
            select(Speech)
            .options(defer(col(Speech.transcript)))  # type: ignore[arg-type]
            .where(col(Speech.report_id).in_(report_ids))
            .where(col(Speech.speaker).is_not(None))
            .where(col(Speech.speaker) != _NO_SPEAKER_LABEL)
            .where(~col(Speech.speaker).regexp_match(excluded_speaker_pattern))
            .distinct(col(Speech.report_id))
            .order_by(col(Speech.report_id), col(Speech.ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_all_first_by_report_ids(self, report_ids: list[int]) -> list[Speech]:
        statement = (
            select(Speech)
            .where(col(Speech.report_id).in_(report_ids))
            .distinct(col(Speech.report_id))
            .order_by(col(Speech.report_id), col(Speech.ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_first_by_report_id(self, report_id: int) -> Optional[Speech]:
        statement = (
            select(Speech)
            .where(Speech.report_id == report_id)
            .order_by(Speech.ordinal)
            .limit(1)
        )
        return self.session.exec(statement).first()

    def get_report_id_to_speech_count_by_membership_ids(
        self, membership_ids: list[int]
    ) -> dict[int, int]:
        statement = (
            select(Speech.report_id, func.count())
            .where(Speech.speaker_id.in_(membership_ids))
            .group_by(Speech.report_id)
        )
        rows = self.session.exec(statement).all()
        return {report_id: speech_count for report_id, speech_count in rows}

    def get_report_id_to_speech_count_by_report_ids(
        self, report_ids: list[int]
    ) -> dict[int, int]:
        statement = (
            select(col(Speech.report_id), func.count())
            .where(col(Speech.report_id).in_(report_ids))
            .group_by(col(Speech.report_id))
        )
        rows = self.session.exec(statement).all()
        return {
            report_id: speech_count
            for report_id, speech_count in rows
            if report_id is not None
        }

    def get_membership_id_to_sitting_dates_by_membership_ids_and_sitting_date_before(
        self, membership_ids: list[int], sitting_date: date
    ) -> dict[int, list[date]]:
        statement = (
            select(col(Speech.speaker_id), func.date(col(Report.sitting_date)))
            .join(Report, col(Report.id) == col(Speech.report_id))
            .where(col(Speech.speaker_id).in_(membership_ids))
            .where(col(Report.sitting_date) < datetime.combine(sitting_date, time.min))
            .distinct()
            .order_by(func.date(col(Report.sitting_date)))
        )
        rows = self.session.exec(statement).all()
        membership_id_to_sitting_dates: dict[int, list[date]] = {}
        for membership_id, speech_sitting_date in rows:
            if membership_id is None:
                continue
            membership_id_to_sitting_dates.setdefault(membership_id, []).append(
                speech_sitting_date
            )
        return membership_id_to_sitting_dates

    def get_report_id_to_first_speech_ordinal_by_membership_ids(
        self, membership_ids: list[int]
    ) -> dict[Optional[int], int]:
        statement = (
            select(Speech.report_id, func.min(Speech.ordinal))
            .where(col(Speech.speaker_id).in_(membership_ids))
            .group_by(col(Speech.report_id))
        )
        rows = self.session.exec(statement).all()
        return {report_id: ordinal for report_id, ordinal in rows}

    def get_report_id_to_first_speech_ordinal_by_membership_ids_and_report_ids(
        self, membership_ids: list[int], report_ids: list[int]
    ) -> dict[Optional[int], int]:
        statement = (
            select(Speech.report_id, func.min(Speech.ordinal))
            .where(col(Speech.speaker_id).in_(membership_ids))
            .where(col(Speech.report_id).in_(report_ids))
            .group_by(col(Speech.report_id))
        )
        rows = self.session.exec(statement).all()
        return {report_id: ordinal for report_id, ordinal in rows}

    def get_all_most_found_by_report_ids_and_report_search_units_filtered(
        self,
        report_ids: list[int],
        report_search_units: tuple[ReportSearchUnit, ...],
        membership_ids: Optional[list[int]],
    ) -> list[Speech]:
        filters = [
            col(Speech.report_id).in_(report_ids),
            # NOTE: the function, not the operator, so the planner reads the page's reports by id rather than a common word's whole entry in the full-text index
            func.ts_match_vq(
                Speech.transcript_tsv,
                get_report_search_any_unit_tsquery(report_search_units),
            ),
        ]
        if membership_ids is not None:
            filters.append(col(Speech.speaker_id).in_(membership_ids))
        found_unit_count = reduce(
            lambda left, right: left + right,
            [
                cast(
                    and_(
                        *get_report_search_unit_paragraph_filters(
                            unit,
                            Speech.transcript_tsv,  # pyright: ignore[reportArgumentType]
                            Speech.transcript,  # pyright: ignore[reportArgumentType]
                        )
                    ),
                    Integer,
                )
                for unit in report_search_units
            ],
        )
        statement = (
            select(Speech, found_unit_count)
            .options(defer(Speech.transcript))  # pyright: ignore[reportArgumentType]
            .where(*filters)
            .distinct(col(Speech.report_id))
            .order_by(
                col(Speech.report_id), found_unit_count.desc(), col(Speech.ordinal)
            )
        )
        rows = self.session.exec(statement).all()
        # NOTE: the filter reads a phrase or wildcard by its stems, so a report whose title alone holds it can have a paragraph with the stems and not the words; that paragraph found nothing
        return [speech for speech, speech_unit_count in rows if speech_unit_count > 0]

    def get_count(self) -> int:
        statement = select(func.count()).select_from(Speech)
        return self.session.exec(statement).one()

    def get_count_with_membership_id(self) -> int:
        statement = (
            select(func.count())
            .select_from(Speech)
            .where(Speech.speaker_id.is_not(None))
        )
        return self.session.exec(statement).one()

    def get_all_by_query_filtered(
        self,
        query: str,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        membership_ids: Optional[list[int]],
        location_name: Optional[str],
        excluded_speaker_patterns: tuple[str, ...],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        sort: SearchSort,
        limit: int,
        offset: int,
        is_index_walked: bool,
    ) -> list[Speech]:
        rank_tsquery = get_rank_tsquery(query)
        # NOTE: no date-index order for a filtered wildcard search, because no rum index matches its words, so walking the index would read every entry in it
        is_date_index_ordered = (
            sort != SearchSort.RELEVANCE
            and membership_ids is None
            and report_ids is None
            and not (
                is_wildcard_word_in_query(query)
                and _is_report_filtered(
                    parliament_number, date_from, date_to, report_type
                )
            )
        )
        # NOTE: a search inside a report list (a Ministry, an Act, an asker or one report) is ranked after filtering too, unless it has a non-ASCII character or a quote or punctuation inside a word, because the rum index walks every match of a broad word in rank order to keep the few inside the list, 127,000 buffers for minister under Health against 22,000 ranked after filtering; the exception keeps the index's order for covid-19 and 5,000, which differs from their <=> distance; Python counts ½, ² and ₂ as word characters while Postgres splits a word at them into a phrase, so minister OR 3½years changed page 1 under Health until any non-ASCII search kept the index's order
        # NOTE: a report type with a hyphenated word is ranked after filtering too, because Postgres reads the word as a phrase and the rum index returns a phrase's matches in an order that disagrees with their <=> distance, so without it the page would depend on the plan; other punctuation that Postgres also reads as a phrase (a comma in a number such as "5,000", an en dash, U+2011, "o'clock", "3.30pm") is not covered, and those pages keep the plan's order
        # NOTE: a quoted OR search is always ranked after filtering, because otherwise Postgres can scan the rum index with the whole query as its condition and the ranking query as its order, and for a quoted OR search rum 1.3.15 drops rows from that scan: "prime minister" OR "deputy prime minister" lost one from page 1
        # NOTE: a hyphenated or two-word spelling beside another one is an OR with a phrase in it, so it is ranked after filtering for the same two reasons
        # NOTE: a checked spelling is ranked by another query than it is matched by, which is the case rum drops rows from, so it is ranked after filtering too
        # NOTE: a distance connector or a wildcard word is always ranked after filtering, because the rum index returns phrase and prefix matches in an order that disagrees with their <=> distance; for govern /3 polici page 1 from the index shared no id with page 1 ranked after filtering
        # NOTE: a date range on plain words ranks from the index, because the range is a column of ix_speech_transcript_tsv_sitting_date_rum, so the planner can read a short range from that index and rank only its matches, or walk ix_speech_transcript_tsv_rum in rank order, through the range's years only, for a long one; on the desktop copy government from 1965 to 2026 read 420 buffers instead of 111,051 with the same page 1; quotes or punctuation inside a word keep ranking after filtering, because Postgres can read either as a phrase, and covid-19 and 5,000 came back from the index in a different order
        is_date_ranged = date_from is not None or date_to is not None
        is_ranked_after_filtering = (
            (is_date_ranged and is_quote_or_punctuated_word_in_query(query))
            or membership_ids is not None
            or (
                report_ids is not None
                and query.isascii()
                and not is_quote_or_punctuated_word_in_query(query)
            )
            or is_quoted_or_query(query)
            or is_phrase_spelling_in_query(query)
            or is_checked_spelling_in_query(query)
            or is_distance_checked_in_query(query)
            or is_wildcard_word_in_query(query)
            or (report_type is not None and is_hyphenated_word_in_query(query))
        )
        # NOTE: a relevance search of plain ASCII words filters the years inside ix_speech_transcript_tsv_rum, which otherwise walked every match of a word in rank order to keep the few inside the dates; a non-ASCII character or a quote or punctuation inside a word keeps today's statement, because covid-19, 5,000 and minister OR 3½years came back from the index in a different order
        is_plain_word_relevance = (
            sort == SearchSort.RELEVANCE
            and not is_ranked_after_filtering
            and query.isascii()
            and not is_quote_or_punctuated_word_in_query(query)
        )
        filtered_parliament_number = parliament_number
        first_day, last_day = date_from, date_to
        sitting_date_filters = []
        # NOTE: such a search also filters a Parliament by its first and last sitting dates, as literal midnight timestamps, instead of joining report: Parliaments never overlap in date and speech.sitting_date is its report's, so the dates keep the same speeches, and the join probed report for each match, 17,000 pages against 8,800 for minister in the 14th Parliament
        if is_plain_word_relevance and parliament_number is not None:
            first_sitting_date, last_sitting_date = self.session.exec(
                select(
                    func.min(Report.sitting_date), func.max(Report.sitting_date)
                ).where(Report.parliament_number == parliament_number)
            ).one()
            if first_sitting_date is not None and last_sitting_date is not None:
                filtered_parliament_number = None
                sitting_date_filters = [
                    col(Speech.sitting_date) >= first_sitting_date,
                    col(Speech.sitting_date) <= last_sitting_date,
                ]
                first_day = max(first_day or date.min, first_sitting_date.date())
                last_day = min(last_day or date.max, last_sitting_date.date())
        # NOTE: no year filter past 40 years, because the index reads a list for each year: from 1965 to 2026 housing read 4,400 pages with it and 3,800 without, while from 1990 to 2026 government read 6,400 with it and 9,000 without
        # NOTE: nor inside one calendar year or from before 1965, because Postgres multiplies the year's selectivity by the dates' as if they were independent and then misjudges the plan: minister in 2024 read 6,219 pages with it and 5,386 without, and in the 1959 Assembly term 18,766 and 12,684
        if (
            is_plain_word_relevance
            and first_day is not None
            and last_day is not None
            and first_day.year >= _FIRST_PARLIAMENT_YEAR
            and 0 < last_day.year - first_day.year < _MAX_SITTING_YEARS
        ):
            sitting_date_filters.append(
                _get_sitting_year_filter(first_day.year, last_day.year)
            )
        query_filters = _get_query_filters(
            query,
            filtered_parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            location_name,
            excluded_speaker_patterns,
            excluded_report_ids,
            report_ids,
        )
        query_filters.extend(sitting_date_filters)
        # NOTE: only a date-index order gets the Parliament's date range from a subquery, because the rum index reads a range but not a Parliament, and the range made a relevance search read 25 times the buffers
        if parliament_number is not None and is_date_index_ordered:
            query_filters.extend(
                _get_parliament_sitting_date_filters(parliament_number)
            )
        speech_ordering = _get_speech_ordering(
            sort, rank_tsquery, is_ranked_after_filtering, is_date_index_ordered
        )
        statement = (
            _get_with_report_required(
                select(Speech),
                filtered_parliament_number is not None
                or _is_dated_by_report(query, date_from, date_to),
            )
            .where(*query_filters)
            .order_by(*speech_ordering)
            .limit(limit)
            .offset(offset)
        )
        if is_index_walked:
            return self._get_all_walking_index(statement)
        return list(self.session.exec(statement).all())

    def get_all_filtered(
        self,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        sort: SearchSort,
        limit: int,
        offset: int,
    ) -> list[Speech]:
        statement = (
            select(Speech)
            .join(Report, Report.id == Speech.report_id)
            .where(
                *_get_report_filters(
                    parliament_number,
                    date_from,
                    date_to,
                    report_type,
                    excluded_report_ids,
                    report_ids,
                )
            )
            .order_by(*_get_browse_ordering(sort, Report.sitting_date))
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.exec(statement).all())

    def get_all_by_membership_ids_filtered(
        self,
        membership_ids: list[int],
        location_name: Optional[str],
        excluded_speaker_patterns: tuple[str, ...],
        excluded_words_query: str,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        sort: SearchSort,
        limit: int,
        offset: int,
    ) -> list[Speech]:
        # NOTE: the page's ids first, from columns ix_speech_speaker_id holds, so without excluded words only the page's own rows are read from the speech table; excluded words test transcript_tsv, which the index does not hold, so each candidate row is read from the heap
        page_speech_ids = (
            _get_with_report_required(
                select(Speech.id),
                _is_report_filtered(parliament_number, date_from, date_to, report_type),
            )
            .where(Speech.speaker_id.in_(membership_ids))
            .where(*_get_location_name_filters(location_name, membership_ids))
            .where(*_get_excluded_speaker_filters(excluded_speaker_patterns))
            .where(
                *get_excluded_words_filters(
                    excluded_words_query, Speech.transcript_tsv, Speech.transcript
                )
            )
            .where(
                *_get_report_filters(
                    parliament_number,
                    date_from,
                    date_to,
                    report_type,
                    excluded_report_ids,
                    report_ids,
                )
            )
            .order_by(*_get_browse_ordering(sort, Speech.sitting_date))
            .limit(limit)
            .offset(offset)
            .subquery()
        )
        statement = (
            select(Speech)
            .join(page_speech_ids, page_speech_ids.c.id == Speech.id)
            .order_by(*_get_browse_ordering(sort, Speech.sitting_date))
        )
        return list(self.session.exec(statement).all())

    def get_count_by_query_filtered(
        self,
        query: str,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        membership_ids: Optional[list[int]],
        location_name: Optional[str],
        excluded_speaker_patterns: tuple[str, ...],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        limit: int,
        is_planned_for_every_match: bool,
        is_index_walked: bool,
    ) -> int:
        query_filters = _get_query_filters(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            location_name,
            excluded_speaker_patterns,
            excluded_report_ids,
            report_ids,
        )
        # NOTE: the count reads the Parliament's date range too, so the rum index on transcript_tsv and sitting_date reads only that span instead of every match; not for a wildcard word, which no rum index matches, so the range would read the whole date index
        if parliament_number is not None and not is_wildcard_word_in_query(query):
            query_filters.extend(
                _get_parliament_sitting_date_filters(parliament_number)
            )
        matching_ids = _get_with_report_required(
            select(Speech.id),
            parliament_number is not None
            or _is_dated_by_report(query, date_from, date_to),
        ).where(*query_filters)
        if is_planned_for_every_match:
            # NOTE: materialized, so Postgres plans to find every match and still stops at the limit; planned for the limit, it walked every match of the word looking for the few in the report list, and housing under Health read 61,800 buffers instead of 2,700; not for every count, because it reads the whole index entry of each word first, which cost a list of 16 words about 0.6 s
            query_matches = matching_ids.cte("query_match").prefix_with("MATERIALIZED")
            matching_ids = select(query_matches.c.id)
        statement = select(func.count()).select_from(
            matching_ids.limit(limit).subquery()
        )
        if not is_index_walked:
            return self.session.exec(statement).one()
        self._set_scans_that_ignore_index_order(False)
        match_count = self.session.exec(statement).one()
        self._set_scans_that_ignore_index_order(True)
        return match_count

    def get_count_filtered(
        self,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        limit: int,
    ) -> int:
        matching_ids = (
            select(Speech.id)
            .join(Report, Report.id == Speech.report_id)
            .where(
                *_get_report_filters(
                    parliament_number,
                    date_from,
                    date_to,
                    report_type,
                    excluded_report_ids,
                    report_ids,
                )
            )
            .limit(limit)
        )
        statement = select(func.count()).select_from(matching_ids.subquery())
        return self.session.exec(statement).one()

    def get_count_by_membership_ids_filtered(
        self,
        membership_ids: list[int],
        location_name: Optional[str],
        excluded_speaker_patterns: tuple[str, ...],
        excluded_words_query: str,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        limit: int,
    ) -> int:
        matching_ids = (
            _get_with_report_required(
                select(Speech.id),
                _is_report_filtered(parliament_number, date_from, date_to, report_type),
            )
            .where(Speech.speaker_id.in_(membership_ids))
            .where(*_get_location_name_filters(location_name, membership_ids))
            .where(*_get_excluded_speaker_filters(excluded_speaker_patterns))
            .where(
                *get_excluded_words_filters(
                    excluded_words_query, Speech.transcript_tsv, Speech.transcript
                )
            )
            .where(
                *_get_report_filters(
                    parliament_number,
                    date_from,
                    date_to,
                    report_type,
                    excluded_report_ids,
                    report_ids,
                )
            )
            .limit(limit)
        )
        statement = select(func.count()).select_from(matching_ids.subquery())
        return self.session.exec(statement).one()

    def get_report_id_to_speech_count_by_query_filtered(
        self,
        query: str,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        membership_ids: Optional[list[int]],
        location_name: Optional[str],
        excluded_speaker_patterns: tuple[str, ...],
        excluded_report_ids: list[int],
        report_ids: list[int],
    ) -> dict[int, int]:
        statement = (
            _get_with_report_required(
                select(Speech.report_id, func.count()),
                parliament_number is not None
                or _is_dated_by_report(query, date_from, date_to),
            )
            .where(
                *_get_query_filters(
                    query,
                    parliament_number,
                    date_from,
                    date_to,
                    report_type,
                    membership_ids,
                    location_name,
                    excluded_speaker_patterns,
                    excluded_report_ids,
                    report_ids,
                )
            )
            .group_by(Speech.report_id)
        )
        rows = self.session.exec(statement).all()
        return {report_id: speech_count for report_id, speech_count in rows}

    def get_all_first_per_report_by_query_filtered(
        self,
        query: str,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        membership_ids: Optional[list[int]],
        location_name: Optional[str],
        excluded_speaker_patterns: tuple[str, ...],
        excluded_report_ids: list[int],
        report_ids: list[int],
        sort: SearchSort,
        speeches_per_report: int,
    ) -> list[Speech]:
        # NOTE: the matches of these reports are sorted directly, with no index order to follow, so a relevance search sorts on the distance itself
        speech_ordering = _get_speech_ordering(
            sort, get_rank_tsquery(query), True, False
        )
        position = (
            func.row_number()
            .over(partition_by=col(Speech.report_id), order_by=speech_ordering)
            .label("position")
        )
        first_speeches = (
            _get_with_report_required(
                select(Speech.id, position),
                parliament_number is not None
                or _is_dated_by_report(query, date_from, date_to),
            )
            .where(
                *_get_query_filters(
                    query,
                    parliament_number,
                    date_from,
                    date_to,
                    report_type,
                    membership_ids,
                    location_name,
                    excluded_speaker_patterns,
                    excluded_report_ids,
                    report_ids,
                )
            )
            .subquery()
        )
        statement = (
            select(Speech)
            .join(first_speeches, first_speeches.c.id == Speech.id)
            .where(first_speeches.c.position <= speeches_per_report)
            .order_by(first_speeches.c.position, col(Speech.report_id))
        )
        return list(self.session.exec(statement).all())

    # NOTE: the first `limit` matches the plan finds, which it finds as it did before the ordered read, and only those sorted into the page's order, so a phrase with `limit` matches or fewer is read once and comes back whole, and one with more shows it by returning `limit` of them
    def get_all_limited_before_ordering_by_query_filtered(
        self,
        query: str,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        excluded_report_ids: list[int],
        sort: SearchSort,
        limit: int,
    ) -> list[Speech]:
        query_filters = _get_query_filters(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            None,
            None,
            (),
            excluded_report_ids,
            None,
        )
        # NOTE: the Parliament's date range too, as the count has it, so the rum index on transcript_tsv and sitting_date reads only that span; not by relevance, where that index cannot test the phrase and read 18,484 pages for minister is the minister in the 14th Parliament against 1,376 for the whole record
        if parliament_number is not None and sort != SearchSort.RELEVANCE:
            query_filters.extend(
                _get_parliament_sitting_date_filters(parliament_number)
            )
        limited_speech_ids = (
            _get_with_report_required(select(Speech.id), parliament_number is not None)
            .where(*query_filters)
            .limit(limit)
            .subquery()
        )
        statement = (
            select(Speech)
            .join(limited_speech_ids, limited_speech_ids.c.id == Speech.id)
            .order_by(*_get_speech_ordering(sort, get_rank_tsquery(query), True, False))
        )
        return list(self.session.exec(statement).all())

    def get_report_id_to_speech_count_filtered(
        self,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        excluded_report_ids: list[int],
        report_ids: list[int],
    ) -> dict[int, int]:
        statement = (
            select(Speech.report_id, func.count())
            .join(Report, Report.id == Speech.report_id)
            .where(
                *_get_report_filters(
                    parliament_number,
                    date_from,
                    date_to,
                    report_type,
                    excluded_report_ids,
                    report_ids,
                )
            )
            .group_by(Speech.report_id)
        )
        rows = self.session.exec(statement).all()
        return {report_id: speech_count for report_id, speech_count in rows}

    def get_report_id_to_speech_count_by_membership_ids_filtered(
        self,
        membership_ids: list[int],
        location_name: Optional[str],
        excluded_speaker_patterns: tuple[str, ...],
        excluded_words_query: str,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        excluded_report_ids: list[int],
        report_ids: list[int],
    ) -> dict[int, int]:
        statement = (
            _get_with_report_required(
                select(Speech.report_id, func.count()),
                _is_report_filtered(parliament_number, date_from, date_to, report_type),
            )
            .where(Speech.speaker_id.in_(membership_ids))
            .where(*_get_location_name_filters(location_name, membership_ids))
            .where(*_get_excluded_speaker_filters(excluded_speaker_patterns))
            .where(
                *get_excluded_words_filters(
                    excluded_words_query, Speech.transcript_tsv, Speech.transcript
                )
            )
            .where(
                *_get_report_filters(
                    parliament_number,
                    date_from,
                    date_to,
                    report_type,
                    excluded_report_ids,
                    report_ids,
                )
            )
            .group_by(Speech.report_id)
        )
        rows = self.session.exec(statement).all()
        return {report_id: speech_count for report_id, speech_count in rows}

    def _get_id_to_headline(
        self, speech_ids: list[int], query: str, headline: ColumnElement
    ) -> dict[int, str]:
        marked_terms = get_pattern_marked_terms(get_search_query_groups(query))
        if marked_terms != ():
            return get_id_to_quoted_term_headline(
                self.session.exec(
                    select(
                        Speech.id,
                        Speech.transcript,
                        headline,
                        get_unquoted_words_marked_text(
                            query,
                            Speech.transcript,  # pyright: ignore[reportArgumentType]
                        ),
                    ).where(col(Speech.id).in_(speech_ids))
                ).all(),
                marked_terms,
            )
        statement = select(Speech.id, Speech.transcript, headline).where(
            col(Speech.id).in_(speech_ids)
        )
        rows = self.session.exec(statement).all()
        id_to_sentence = get_id_to_first_match_sentence(
            {speech_id: (text, headline) for speech_id, text, headline in rows}
        )
        sentence_rows = (
            self.session.exec(
                get_sentence_headline_statement(query, id_to_sentence)
            ).all()
            if id_to_sentence != {}
            else []
        )
        return get_id_to_whole_sentence_headline(
            {speech_id: headline for speech_id, _, headline in rows},
            id_to_sentence,
            get_id_to_matching_sentences_headline(sentence_rows),
        )

    def get_id_to_headline_by_ids(
        self, speech_ids: list[int], query: str
    ) -> dict[int, str]:
        return self._get_id_to_headline(
            speech_ids,
            query,
            get_headline(
                query,
                Speech.transcript,  # pyright: ignore[reportArgumentType]
                HEADLINE_OPTIONS,
            ),
        )

    def get_id_to_any_word_headline_by_ids(
        self, speech_ids: list[int], query: str
    ) -> dict[int, str]:
        return self._get_id_to_headline(
            speech_ids,
            query,
            get_any_word_headline(
                query,
                Speech.transcript_tsv,  # pyright: ignore[reportArgumentType]
                Speech.transcript,  # pyright: ignore[reportArgumentType]
                HEADLINE_OPTIONS,
            ),
        )

    def get_all_marked_transcripts_by_report_id_and_query(
        self, report_id: int, query: str
    ) -> list[str]:
        tsquery = func.websearch_to_tsquery(TEXT_SEARCH_CONFIGURATION, query)
        # NOTE: materialized, so the match runs over the report's own speeches; otherwise a common word makes the planner read its whole entry in the full-text index
        report_speeches = (
            select(Speech.transcript, Speech.transcript_tsv)
            .where(Speech.report_id == report_id)
            .cte("report_speech")
            .prefix_with("MATERIALIZED")
        )
        statement = select(
            get_all_matches_marked_text(report_speeches.c.transcript, tsquery)
        ).where(report_speeches.c.transcript_tsv.op("@@")(tsquery))
        return list(self.session.exec(statement).all())

    def get_all_transcripts_by_report_id_and_marked_terms(
        self, report_id: int, marked_terms: tuple[SearchQueryTerm, ...]
    ) -> list[str]:
        statement = (
            select(Speech.transcript)
            .where(Speech.report_id == report_id)
            .where(get_any_marked_term_filter(marked_terms, Speech.transcript))  # pyright: ignore[reportArgumentType]
        )
        return list(self.session.exec(statement).all())

    def get_all_matched_words_by_report_id_and_pattern(
        self, report_id: int, pattern: str
    ) -> list[str]:
        # NOTE: materialized, so the match runs over the report's own speeches; otherwise a common word makes the planner read its whole entry in the full-text index
        report_speeches = (
            select(Speech.transcript)
            .where(Speech.report_id == report_id)
            .cte("report_speech")
            .prefix_with("MATERIALIZED")
        )
        statement = select(
            func.lower(
                func.regexp_matches(
                    report_speeches.c.transcript,
                    pattern,
                    ALL_MATCHES_FLAG + CASE_INSENSITIVE_FLAG,
                    type_=ARRAY(Text),
                )[1]
            )
        ).distinct()
        return list(self.session.exec(statement).all())
