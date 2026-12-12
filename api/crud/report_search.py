from datetime import date
from functools import reduce
from itertools import combinations
from math import comb
from typing import Optional, Union

from sqlalchemy import (
    ARRAY,
    CTE,
    ColumnElement,
    Integer,
    Select,
    Subquery,
    Text,
    and_,
    any_,
    case,
    cast,
    func,
    literal,
    literal_column,
    not_,
    or_,
    union,
    union_all,
)
from sqlalchemy.orm import aliased
from sqlalchemy.orm.util import AliasedClass
from sqlmodel import Session, col, select

from database.report import Report
from database.report_participant import ReportParticipant
from database.report_search import ReportSearch
from database.report_search_word import ReportSearchWord
from database.speech import Speech
from enums import ParticipantRole, ReportType, SearchSort
from utils.search_query import ReportSearchGroup, ReportSearchUnit
from utils.sitting_date import ONE_DAY
from utils.text_search import (
    TEXT_SEARCH_CONFIGURATION,
    get_report_search_any_unit_tsquery,
    get_report_search_unit_paragraph_filters,
    get_report_search_unit_plain_tsquery,
    get_report_search_unit_text_filters,
    get_report_search_unit_tsquery,
)

_FOUND_WEIGHT = literal_column("'C'")
_FOUND_WEIGHT_FILTER = literal_column("'{c}'")
_NO_WORDS_VECTOR = literal_column("''::tsvector")
_NO_FOUND_UNITS = 0
_NO_TITLE_BONUS = 0
_NO_POSITIONS = 0
_NO_REPORTS = 0
_IDF_SMOOTHING = 0.5


def _get_report_filters(
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[ReportType],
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
        filters.append(Report.report_type == report_type)
    if excluded_report_ids:
        filters.append(col(Report.id).not_in(excluded_report_ids))
    if report_ids is not None:
        filters.append(Report.id == any_(literal(report_ids, ARRAY(Integer))))
    return filters


def _get_lexeme_array(lexemes: tuple[str, ...]) -> ColumnElement:
    return literal(list(lexemes), ARRAY(Text))


def _get_found_vector(
    tsv_column: ColumnElement, lexemes: tuple[str, ...]
) -> ColumnElement:
    if lexemes == ():
        return _NO_WORDS_VECTOR
    # NOTE: the report's vector cut to the searched words, built once per report, so the large vector is read once and every word is checked on the small one
    return func.ts_filter(
        func.setweight(tsv_column, _FOUND_WEIGHT, _get_lexeme_array(lexemes)),
        _FOUND_WEIGHT_FILTER,
    )


def _get_group_lexemes(group: ReportSearchGroup) -> tuple[str, ...]:
    return tuple(
        sorted({lexeme for unit in group.positive_units for lexeme in unit.lexemes})
    )


def _get_all_units_tsquery(units: tuple[ReportSearchUnit, ...]) -> ColumnElement:
    return reduce(
        lambda left, right: left.op("&&")(right),
        [get_report_search_unit_plain_tsquery(unit) for unit in units],
    )


def _get_most_counted_units_tsquery(
    group: ReportSearchGroup, max_prefilter_combination_count: int
) -> ColumnElement:
    if (
        group.min_counted_unit_count == 1
        or comb(len(group.counted_units), group.min_counted_unit_count)
        > max_prefilter_combination_count
    ):
        # NOTE: any one word, and the row check counts the rest; the full OR of combinations grows past what the index answers quickly
        return reduce(
            lambda left, right: left.op("||")(right),
            [
                get_report_search_unit_plain_tsquery(unit)
                for unit in group.counted_units
            ],
        )
    # NOTE: any m of the words as one tsquery the index answers, (a & b) | (a & c) | (b & c)
    return reduce(
        lambda left, right: left.op("||")(right),
        [
            _get_all_units_tsquery(units)
            for units in combinations(group.counted_units, group.min_counted_unit_count)
        ],
    )


def _get_report_vector_filters(
    group: ReportSearchGroup, max_prefilter_combination_count: int
) -> list[ColumnElement]:
    tsqueries = [
        *(
            [_get_most_counted_units_tsquery(group, max_prefilter_combination_count)]
            if group.counted_units != ()
            else []
        ),
        *[get_report_search_unit_plain_tsquery(unit) for unit in group.required_units],
        # NOTE: NOT has report scope, so a report that holds an excluded word anywhere is left out; checked in the same pass as the words the report needs
        *[
            func.tsquery_not(get_report_search_unit_tsquery(unit))
            for unit in group.excluded_units
            if not unit.is_paragraph_scoped
        ],
    ]
    if tsqueries == []:
        return []
    return [
        ReportSearch.search_tsv.op("@@")(
            reduce(lambda left, right: left.op("&&")(right), tsqueries)
        )
    ]


def _get_participant_role_filters(
    speech: Union[type[Speech], AliasedClass[Speech]],
    participant_roles: Optional[tuple[ParticipantRole, ...]],
) -> list[ColumnElement]:
    if participant_roles is None:
        return []
    # NOTE: a member holds a role from the paragraph its first_ordinal names until their next role starts, so an asker's paragraphs after the answer are their follow-up, not their question; a scalar subquery and not the EXISTS of crud/speech.py, because with EXISTS Postgres planned report matches from every paragraph of the part and sorted all speech rows, 3.1 s against 1.0 s on the 3 December restore
    paragraph_role = (
        select(ReportParticipant.role)
        .where(ReportParticipant.report_id == speech.report_id)
        .where(ReportParticipant.speaker_id == speech.speaker_id)
        .where(ReportParticipant.first_ordinal <= speech.ordinal)
        .order_by(
            col(ReportParticipant.first_ordinal).desc(),
            col(ReportParticipant.ordinal).desc(),
        )
        .limit(1)
        .scalar_subquery()
    )
    return [paragraph_role.in_(participant_roles)]


def _get_counted_paragraph_filters(
    speech: Union[type[Speech], AliasedClass[Speech]],
    membership_ids: Optional[list[int]],
    participant_roles: Optional[tuple[ParticipantRole, ...]],
) -> list[ColumnElement]:
    filters = []
    if membership_ids is not None:
        filters.append(col(speech.speaker_id).in_(membership_ids))
    filters.extend(_get_participant_role_filters(speech, participant_roles))
    return filters


def _is_counted_in_paragraphs(
    membership_ids: Optional[list[int]],
    participant_roles: Optional[tuple[ParticipantRole, ...]],
) -> bool:
    return membership_ids is not None or participant_roles is not None


# NOTE: with a person or a question part the words count only in those paragraphs, pooled within each report, and the report's length is the length of those paragraphs
def _get_counted_paragraphs(
    group: ReportSearchGroup,
    membership_ids: Optional[list[int]],
    participant_roles: Optional[tuple[ParticipantRole, ...]],
) -> Subquery:
    counted_speech = aliased(Speech)
    filters = [
        *_get_counted_paragraph_filters(Speech, membership_ids, participant_roles),
        col(Speech.report_id).is_not(None),
    ]
    if group.positive_units != ():
        filters.append(
            col(Speech.report_id).in_(
                select(counted_speech.report_id)
                .where(
                    *_get_counted_paragraph_filters(
                        counted_speech, membership_ids, participant_roles
                    )
                )
                .where(
                    counted_speech.transcript_tsv.op("@@")(
                        get_report_search_any_unit_tsquery(group.positive_units)
                    )
                )
            )
        )
    statement = (
        select(
            Speech.report_id,
            func.sum(func.char_length(col(Speech.transcript))).label("character_count"),
            func.tsvector_agg(
                _get_found_vector(
                    Speech.transcript_tsv,  # pyright: ignore[reportArgumentType]
                    _get_group_lexemes(group),
                )
            ).label("found"),
        )
        .where(*filters)
        .group_by(col(Speech.report_id))
    )
    return statement.subquery()


def _get_candidates(
    group: ReportSearchGroup,
    membership_ids: Optional[list[int]],
    participant_roles: Optional[tuple[ParticipantRole, ...]],
    report_filters: list[ColumnElement],
    max_prefilter_combination_count: int,
) -> Subquery:
    report_vector_filters = _get_report_vector_filters(
        group, max_prefilter_combination_count
    )
    # NOTE: OFFSET 0 keeps the subquery whole, so the found vector is built once per report rather than in every check that reads it
    if not _is_counted_in_paragraphs(membership_ids, participant_roles):
        statement = (
            select(  # pyright: ignore[reportCallIssue]
                ReportSearch.report_id,
                ReportSearch.character_count,
                Report.title_tsv,
                Report.title,
                Report.sitting_date,
                _get_found_vector(
                    ReportSearch.search_tsv,  # pyright: ignore[reportArgumentType]
                    _get_group_lexemes(group),
                ).label("found"),
            )
            .join(Report, Report.id == ReportSearch.report_id)
            .where(*report_vector_filters)
            .where(*report_filters)
            .offset(0)
        )
        return statement.subquery()
    counted_paragraphs = _get_counted_paragraphs(
        group, membership_ids, participant_roles
    )
    statement = (
        select(  # pyright: ignore[reportCallIssue]
            counted_paragraphs.c.report_id,
            counted_paragraphs.c.character_count,
            Report.title_tsv,
            Report.title,
            Report.sitting_date,
            counted_paragraphs.c.found,
        )
        .select_from(counted_paragraphs)
        .join(ReportSearch, ReportSearch.report_id == counted_paragraphs.c.report_id)
        .join(Report, Report.id == counted_paragraphs.c.report_id)
        .where(*report_vector_filters)
        .where(*report_filters)
        .offset(0)
    )
    return statement.subquery()


def _get_title_match(unit: ReportSearchUnit, candidates: Subquery) -> ColumnElement:
    return and_(
        candidates.c.title_tsv.op("@@")(get_report_search_unit_tsquery(unit)),
        *get_report_search_unit_text_filters(unit, candidates.c.title),
    )


def _get_paragraph_match(
    unit: ReportSearchUnit,
    candidates: Subquery,
    membership_ids: Optional[list[int]],
    participant_roles: Optional[tuple[ParticipantRole, ...]],
) -> ColumnElement:
    # NOTE: a report id that is NULL would turn NOT IN into NULL and drop every report, so the paragraphs outside a report are left out
    filters = [
        col(Speech.report_id).is_not(None),
        *get_report_search_unit_paragraph_filters(
            unit,
            Speech.transcript_tsv,  # pyright: ignore[reportArgumentType]
            Speech.transcript,  # pyright: ignore[reportArgumentType]
        ),
    ]
    filters.extend(
        _get_counted_paragraph_filters(Speech, membership_ids, participant_roles)
    )
    # NOTE: one pass over the paragraph index for every candidate, not one probe per report
    return candidates.c.report_id.in_(select(Speech.report_id).where(*filters))


def _get_unit_match(
    unit: ReportSearchUnit,
    candidates: Subquery,
    membership_ids: Optional[list[int]],
    participant_roles: Optional[tuple[ParticipantRole, ...]],
) -> ColumnElement:
    if not unit.is_paragraph_scoped:
        return candidates.c.found.op("@@")(get_report_search_unit_tsquery(unit))
    if _is_counted_in_paragraphs(membership_ids, participant_roles):
        return _get_paragraph_match(unit, candidates, membership_ids, participant_roles)
    return or_(
        _get_title_match(unit, candidates),
        _get_paragraph_match(unit, candidates, None, None),
    )


def _get_found_unit_count(
    group: ReportSearchGroup,
    candidates: Subquery,
    membership_ids: Optional[list[int]],
    participant_roles: Optional[tuple[ParticipantRole, ...]],
) -> ColumnElement:
    if group.counted_units == ():
        return literal(_NO_FOUND_UNITS)
    return reduce(
        lambda left, right: left + right,
        [
            cast(
                _get_unit_match(unit, candidates, membership_ids, participant_roles),
                Integer,
            )
            for unit in group.counted_units
        ],
    )


def _get_match_filters(
    group: ReportSearchGroup,
    candidates: Subquery,
    membership_ids: Optional[list[int]],
    participant_roles: Optional[tuple[ParticipantRole, ...]],
) -> list[ColumnElement]:
    return [
        *[
            _get_unit_match(unit, candidates, membership_ids, participant_roles)
            for unit in group.required_units
        ],
        # NOTE: an excluded phrase or connector leaves out a report that holds it in any paragraph or the title, whoever spoke it
        *[
            not_(
                or_(
                    _get_title_match(unit, candidates),
                    _get_paragraph_match(unit, candidates, None, None),
                )
            )
            for unit in group.excluded_units
            if unit.is_paragraph_scoped
        ],
        *(
            [
                _get_found_unit_count(
                    group, candidates, membership_ids, participant_roles
                )
                >= group.min_counted_unit_count
            ]
            if group.counted_units != ()
            else []
        ),
    ]


def _get_report_search_figures(max_character_count: int) -> CTE:
    return (
        select(
            func.count().label("report_count"),
            func.avg(
                func.least(ReportSearch.character_count, max_character_count)
            ).label("mean_character_count"),
        )
        .cte("report_search_figures")
        .prefix_with("MATERIALIZED")
    )


def _get_unit_score(
    unit: ReportSearchUnit,
    candidates: Subquery,
    report_search_figures: CTE,
    term_frequency_saturation: float,
    length_normalization: float,
    title_mention_bonus: int,
    max_character_count: int,
) -> ColumnElement:
    lexeme_array = _get_lexeme_array(unit.lexemes)
    found_lexeme = (
        func.unnest(candidates.c.found)
        .table_valued("lexeme", "positions", "weights")
        .alias()
    )
    position_count = (
        select(func.max(func.cardinality(found_lexeme.c.positions)))
        .select_from(found_lexeme)
        .where(found_lexeme.c.lexeme == any_(lexeme_array))
        .scalar_subquery()
    )
    # NOTE: a word in the title counts as more mentions before saturation, so it lifts a short report more than a long debate
    term_frequency = func.coalesce(position_count, _NO_POSITIONS) + case(
        (_get_title_match(unit, candidates), title_mention_bonus),
        else_=_NO_TITLE_BONUS,
    )
    document_frequency = (
        select(func.coalesce(func.min(ReportSearchWord.report_count), _NO_REPORTS))
        .where(ReportSearchWord.lexeme == any_(lexeme_array))
        .scalar_subquery()
    )
    report_count = select(report_search_figures.c.report_count).scalar_subquery()
    mean_character_count = select(
        report_search_figures.c.mean_character_count
    ).scalar_subquery()
    inverse_document_frequency = func.ln(
        1
        + (report_count - document_frequency + _IDF_SMOOTHING)
        / (document_frequency + _IDF_SMOOTHING)
    )
    # NOTE: length is capped where the report vector stops counting positions, so a long debate is not penalised for mentions its vector never kept
    length_saturation = term_frequency_saturation * (
        1
        - length_normalization
        + length_normalization
        * func.least(candidates.c.character_count, max_character_count)
        / mean_character_count
    )
    return (
        inverse_document_frequency
        * term_frequency
        * (term_frequency_saturation + 1)
        / (term_frequency + length_saturation)
    )


def _get_group_score(
    group: ReportSearchGroup,
    candidates: Subquery,
    report_search_figures: CTE,
    term_frequency_saturation: float,
    length_normalization: float,
    title_mention_bonus: int,
    max_character_count: int,
) -> ColumnElement:
    if group.positive_units == ():
        return literal(0.0)
    return reduce(
        lambda left, right: left + right,
        [
            _get_unit_score(
                unit,
                candidates,
                report_search_figures,
                term_frequency_saturation,
                length_normalization,
                title_mention_bonus,
                max_character_count,
            )
            for unit in group.positive_units
        ],
    )


def _get_sitting_date_ordering(
    sort: SearchSort, sitting_date: ColumnElement
) -> ColumnElement:
    if sort == SearchSort.OLDEST:
        return sitting_date.asc()
    return sitting_date.desc()


def _get_group_report_ids(
    group: ReportSearchGroup,
    membership_ids: Optional[list[int]],
    participant_roles: Optional[tuple[ParticipantRole, ...]],
    report_filters: list[ColumnElement],
    max_prefilter_combination_count: int,
) -> Select:
    candidates = _get_candidates(
        group,
        membership_ids,
        participant_roles,
        report_filters,
        max_prefilter_combination_count,
    )
    return select(candidates.c.report_id, candidates.c.sitting_date).where(
        *_get_match_filters(group, candidates, membership_ids, participant_roles)
    )


def _get_scored_group_report_ids(
    group: ReportSearchGroup,
    membership_ids: Optional[list[int]],
    participant_roles: Optional[tuple[ParticipantRole, ...]],
    report_filters: list[ColumnElement],
    report_search_figures: CTE,
    term_frequency_saturation: float,
    length_normalization: float,
    title_mention_bonus: int,
    max_character_count: int,
    max_prefilter_combination_count: int,
) -> Select:
    candidates = _get_candidates(
        group,
        membership_ids,
        participant_roles,
        report_filters,
        max_prefilter_combination_count,
    )
    return select(
        candidates.c.report_id,
        candidates.c.sitting_date,
        _get_found_unit_count(
            group, candidates, membership_ids, participant_roles
        ).label("found_unit_count"),
        _get_group_score(
            group,
            candidates,
            report_search_figures,
            term_frequency_saturation,
            length_normalization,
            title_mention_bonus,
            max_character_count,
        ).label("score"),
    ).where(*_get_match_filters(group, candidates, membership_ids, participant_roles))


class CRUDReportSearch:
    def __init__(self, session: Session):
        self.session = session

    def get_websearch_query_to_tsquery_text_by_websearch_queries(
        self, websearch_queries: list[str]
    ) -> dict[str, str]:
        websearch_query = func.unnest(
            literal(websearch_queries, ARRAY(Text))
        ).column_valued("websearch_query")
        statement = select(
            websearch_query,
            cast(
                func.websearch_to_tsquery(TEXT_SEARCH_CONFIGURATION, websearch_query),
                Text,
            ),
        )
        rows = self.session.exec(statement).all()
        return {query: tsquery_text for query, tsquery_text in rows}

    def get_all_report_ids_by_report_search_groups_filtered_by_relevance(
        self,
        report_search_groups: tuple[ReportSearchGroup, ...],
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[ReportType],
        membership_ids: Optional[list[int]],
        participant_roles: Optional[tuple[ParticipantRole, ...]],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        term_frequency_saturation: float,
        length_normalization: float,
        title_mention_bonus: int,
        max_character_count: int,
        max_prefilter_combination_count: int,
        limit: int,
        offset: int,
    ) -> list[int]:
        report_filters = _get_report_filters(
            parliament_number,
            date_from,
            date_to,
            report_type,
            excluded_report_ids,
            report_ids,
        )
        report_search_figures = _get_report_search_figures(max_character_count)
        matches = union_all(
            *[
                _get_scored_group_report_ids(
                    group,
                    membership_ids,
                    participant_roles,
                    report_filters,
                    report_search_figures,
                    term_frequency_saturation,
                    length_normalization,
                    title_mention_bonus,
                    max_character_count,
                    max_prefilter_combination_count,
                )
                for group in report_search_groups
            ]
        ).subquery()
        # NOTE: a report found by two OR groups keeps its best row
        best_matches = (
            select(
                matches.c.report_id,
                matches.c.sitting_date,
                matches.c.found_unit_count,
                matches.c.score,
            )
            .distinct(matches.c.report_id)
            .order_by(
                matches.c.report_id,
                matches.c.found_unit_count.desc(),
                matches.c.score.desc(),
            )
            .subquery()
        )
        statement = (
            select(best_matches.c.report_id)
            .order_by(
                best_matches.c.found_unit_count.desc(),
                best_matches.c.score.desc(),
                best_matches.c.sitting_date.desc(),
                best_matches.c.report_id,
            )
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.exec(statement).all())

    def get_all_report_ids_by_report_search_groups_filtered(
        self,
        report_search_groups: tuple[ReportSearchGroup, ...],
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[ReportType],
        membership_ids: Optional[list[int]],
        participant_roles: Optional[tuple[ParticipantRole, ...]],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        max_prefilter_combination_count: int,
        sort: SearchSort,
        limit: int,
        offset: int,
    ) -> list[int]:
        report_filters = _get_report_filters(
            parliament_number,
            date_from,
            date_to,
            report_type,
            excluded_report_ids,
            report_ids,
        )
        matches = union(
            *[
                _get_group_report_ids(
                    group,
                    membership_ids,
                    participant_roles,
                    report_filters,
                    max_prefilter_combination_count,
                )
                for group in report_search_groups
            ]
        ).subquery()
        statement = (
            select(matches.c.report_id)
            .order_by(
                _get_sitting_date_ordering(sort, matches.c.sitting_date),
                matches.c.report_id,
            )
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.exec(statement).all())

    def get_count_by_report_search_groups_filtered(
        self,
        report_search_groups: tuple[ReportSearchGroup, ...],
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[ReportType],
        membership_ids: Optional[list[int]],
        participant_roles: Optional[tuple[ParticipantRole, ...]],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        max_prefilter_combination_count: int,
        limit: int,
    ) -> int:
        report_filters = _get_report_filters(
            parliament_number,
            date_from,
            date_to,
            report_type,
            excluded_report_ids,
            report_ids,
        )
        matching_ids = union(
            *[
                _get_group_report_ids(
                    group,
                    membership_ids,
                    participant_roles,
                    report_filters,
                    max_prefilter_combination_count,
                )
                for group in report_search_groups
            ]
        ).limit(limit)
        statement = select(func.count()).select_from(matching_ids.subquery())
        return self.session.exec(statement).one()
