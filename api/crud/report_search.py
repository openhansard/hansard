import hashlib
from dataclasses import dataclass, replace
from datetime import date, datetime
from functools import reduce
from itertools import combinations
from math import comb
from typing import Optional

from sqlalchemy import (
    ARRAY,
    CTE,
    Boolean,
    ColumnElement,
    CompoundSelect,
    Float,
    Integer,
    Select,
    Subquery,
    Text,
    and_,
    any_,
    case,
    cast,
    except_,
    func,
    intersect,
    literal,
    literal_column,
    not_,
    or_,
    union,
    union_all,
)
from sqlalchemy.orm import aliased
from sqlmodel import Session, col, select

from crud.report import get_report_type_filter
from crud.speech import get_speech_report_filters
from database.report import Report
from database.report_search import ReportSearch
from database.report_search_fact import ReportSearchFact
from database.report_search_wildcard_word import ReportSearchWildcardWord
from database.report_search_word import ReportSearchWord
from database.speech import Speech
from enums import SearchReportType, SearchSort
from utils.search_query import (
    ReportSearchGroup,
    ReportSearchUnit,
    get_form_units,
    get_wildcard_root,
    is_wildcard_matching_stop_word,
)
from utils.sitting_date import ONE_DAY
from utils.text_search import (
    TEXT_SEARCH_CONFIGURATION,
    get_report_search_any_unit_tsquery,
    get_report_search_any_word_tsquery,
    get_report_search_match,
    get_report_search_unit_held_words_filters,
    get_report_search_unit_paragraph_filters,
    get_report_search_unit_plain_tsquery,
    get_report_search_unit_text_filters,
    get_report_search_unit_tsquery,
)

_FOUND_WEIGHT = literal_column("'C'")
_FOUND_WEIGHT_FILTER = literal_column("'{c}'")
_NO_WORDS_VECTOR = literal_column("''::tsvector")
_NO_FOUND_WORDS = 0
_NO_FOUND_UNITS = 0
_NO_TITLE_BONUS = 0
_NO_POSITIONS = 0
_NO_REPORTS = 0
_ONE_FOUND_UNIT = 1
_CHECKED_SPELLING_MENTION_LIMIT = 1
_WORD_COLUMN_HASH_LENGTH = 12
_LEXEME_SEPARATOR = "|"
_PLAIN_TEXT_SEPARATOR = " "
_PLAIN_WORD_ALIAS = "plain_word"
_FOUND_WORD_ALIAS = "found_word"
_FOUND_WORDS_SUBQUERY_NAME = "found_words"
_FOUND_WORDS_KIND = "words"
_FOUND_MENTIONS_KIND = "mentions"
_FOUND_PLAIN_KIND = "plain"
_FOUND_VECTOR_COLUMN = "found"
_IDF_SMOOTHING = 0.5
_FULL_SHARE = 1.0
_LISTED_REPORT_ALIAS = "listed_report"
_WILDCARD_MARKS = "!*?"


@dataclass(frozen=True)
class ReportMatchIds:
    report_ids: list[int]
    # NOTE: None when the statement carries no count, or when the page is empty beyond the first, where no row is left to carry it
    match_count: Optional[int]
    # NOTE: the count stops at this number when it is not the usual 1,000
    count_cap: Optional[int] = None


def _get_report_filters(
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    excluded_report_ids: list[int],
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
        filters.append(col(Report.id).not_in(excluded_report_ids))
    return filters


def _get_report_fact_filters(excluded_report_ids: list[int]) -> list[ColumnElement]:
    # NOTE: a search with no filter has only the takedown filter left to apply
    if excluded_report_ids:
        return [col(ReportSearchFact.report_id).not_in(excluded_report_ids)]
    return []


def _get_filtered_facts(
    report_search_groups: tuple[ReportSearchGroup, ...],
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
    is_word_row_read: bool,
) -> Optional[CTE]:
    # NOTE: a person's words count in that member's paragraphs only and a wildcard group reads the wildcard word list or keeps the GIN prefilter, so neither reads the word rows and neither needs the fact rows cut first; a wildcard beside plain words reads their word rows and takes its facts from this cut, filtered or not
    is_wildcard_beside_plain_words = any(
        _is_wildcard_beside_plain_words(group, membership_ids)
        for group in report_search_groups
    )
    if not is_wildcard_beside_plain_words and (
        is_word_row_read
        or membership_ids is not None
        or not any(_is_word_table_prefilter(group) for group in report_search_groups)
    ):
        return None
    fact_filters: list[ColumnElement] = []
    if parliament_number is not None:
        fact_filters.append(
            col(ReportSearchFact.parliament_number) == parliament_number
        )
    if date_from is not None:
        fact_filters.append(col(ReportSearchFact.sitting_date) >= date_from)
    if date_to is not None:
        fact_filters.append(col(ReportSearchFact.sitting_date) < date_to + ONE_DAY)
    if report_type is not None:
        fact_filters.append(
            get_report_type_filter(col(ReportSearchFact.report_type), report_type)
        )
    if excluded_report_ids:
        fact_filters.append(col(ReportSearchFact.report_id).not_in(excluded_report_ids))
    if report_ids is not None:
        fact_filters.append(
            col(ReportSearchFact.report_id) == any_(literal(report_ids, ARRAY(Integer)))
        )
    # NOTE: MATERIALIZED keeps Postgres from folding the filters into the join, so the fact rows are cut once before the word rows are grouped; every group of an OR search reads the same cut
    return (
        select(  # pyright: ignore[reportCallIssue]
            ReportSearchFact.report_id,
            ReportSearchFact.character_count,
            ReportSearchFact.sitting_date,
            ReportSearchFact.title,
            ReportSearchFact.title_tsv,
        )
        .where(*fact_filters)
        .cte("filtered_facts")
        .prefix_with("MATERIALIZED")
    )


def _is_group_word_read(
    group: ReportSearchGroup,
    membership_ids: Optional[list[int]],
    is_word_row_read: bool,
) -> bool:
    # NOTE: a group with a wildcard reads report_search, unless it is one wildcard beside plain words, and a person's words come from that member's paragraphs, so a filter sends only the other groups to the word rows
    return is_word_row_read or (
        membership_ids is None
        and (
            _is_word_table_prefilter(group)
            or _is_wildcard_beside_plain_words(group, membership_ids)
        )
    )


def _get_empty_page_match_count(offset: int) -> Optional[int]:
    # NOTE: an empty first page means no report matched, but an empty later page leaves no row to carry the count
    return 0 if offset == 0 else None


def _get_report_id_filters(report_ids: Optional[list[int]]) -> list[ColumnElement]:
    if report_ids is None:
        return []
    return [col(Report.id) == any_(literal(report_ids, ARRAY(Integer)))]


def _is_word_row_read(
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    membership_ids: Optional[list[int]],
    report_ids: Optional[list[int]],
) -> bool:
    # NOTE: the word rows list every report that holds a word and are probed for each one before a filter cuts them, so only a search with no filter at all reads them; takedown ids do not count
    return (
        parliament_number is None
        and date_from is None
        and date_to is None
        and report_type is None
        and membership_ids is None
        and report_ids is None
    )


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


# NOTE: a report's vector joins its title and all its paragraphs, so it holds every word of the member's paragraphs, which the match filters check; it is still needed for a word left out of the whole report, and with a Ministry, Act or asked-by list, which is checked on each report the vector lets through
def _get_member_report_vector_filters(
    group: ReportSearchGroup,
    report_ids: Optional[list[int]],
    max_prefilter_combination_count: int,
) -> list[ColumnElement]:
    if (
        report_ids is not None
        or group.is_required_wording_check_skipped
        or any(not unit.is_paragraph_scoped for unit in group.excluded_units)
    ):
        return _get_report_vector_filters(group, max_prefilter_combination_count)
    return []


# NOTE: with a person the words count only in that member's own paragraphs, pooled within each report; a search with words reads only the paragraphs that hold one, because a member can have thousands that hold none
def _get_member_paragraphs(
    group: ReportSearchGroup, membership_ids: list[int]
) -> Subquery:
    statement = (
        select(
            Speech.report_id,
            func.tsvector_agg(
                _get_found_vector(
                    Speech.transcript_tsv,  # pyright: ignore[reportArgumentType]
                    _get_group_lexemes(group),
                )
            ).label("found"),
        )
        .where(col(Speech.speaker_id).in_(membership_ids))
        .where(col(Speech.report_id).is_not(None))
        .group_by(col(Speech.report_id))
    )
    if group.positive_units == ():
        return statement.subquery()
    # NOTE: a paragraph that holds only part of a unit still adds to the score, so it is read, but a report needs one paragraph that holds a whole unit
    return (
        statement.where(
            get_report_search_match(
                Speech.transcript_tsv,  # pyright: ignore[reportArgumentType]
                get_report_search_any_word_tsquery(group.positive_units),
                group.positive_units,
            )
        )
        .having(
            func.bool_or(
                Speech.transcript_tsv.op("@@")(
                    get_report_search_any_unit_tsquery(group.positive_units)
                )
            )
        )
        .subquery()
    )


# NOTE: a report's length counts all the member's paragraphs in it, so it is added up only for the reports that match. The array makes Postgres settle those reports first and fetch their paragraphs in one pass
def _get_member_matches(
    candidates: Subquery,
    membership_ids: list[int],
    match_filters: list[ColumnElement],
) -> Subquery:
    matches = select(*candidates.c).where(*match_filters).cte()
    match_report_ids = func.array(select(matches.c.report_id).scalar_subquery())
    lengths = (
        select(
            Speech.report_id,
            func.sum(func.char_length(col(Speech.transcript))).label("character_count"),
        )
        .where(col(Speech.speaker_id).in_(membership_ids))
        .where(col(Speech.report_id) == any_(match_report_ids))
        .group_by(col(Speech.report_id))
        .subquery()
    )
    return (
        select(  # pyright: ignore[reportCallIssue]
            *matches.c, lengths.c.character_count
        )
        .join(lengths, lengths.c.report_id == matches.c.report_id)
        .subquery()
    )


def _get_word_column_label(lexemes: tuple[str, ...], kind: str) -> str:
    digest = hashlib.sha1(
        _LEXEME_SEPARATOR.join(lexemes).encode(), usedforsecurity=False
    ).hexdigest()[:_WORD_COLUMN_HASH_LENGTH]
    return f"w{digest}_{kind}"


def _get_unit_lexeme_sets(group: ReportSearchGroup) -> list[tuple[str, ...]]:
    return list(
        dict.fromkeys(
            form_unit.lexemes
            for unit in group.positive_units
            for form_unit in get_form_units(unit)
            if form_unit.lexemes != ()
        )
    )


def _is_word_table_prefilter(group: ReportSearchGroup) -> bool:
    # NOTE: a wildcard prefilter is a prefix such as 'crim':*, which the word table cannot answer without a prefix scan, so wildcard groups keep the GIN prefilter on report_search
    terms = [
        term
        for unit in (*group.positive_units, *group.excluded_units)
        for term in unit.terms
    ]
    return group.positive_units != () and not any(term.is_wildcard for term in terms)


def _get_plain_texts(unit: ReportSearchUnit) -> tuple[str, ...]:
    return tuple(
        sorted(
            {
                _PLAIN_TEXT_SEPARATOR.join(
                    term.words if term.split_words == () else term.split_words
                )
                for term in unit.terms
            }
        )
    )


def _get_plain_lexeme_array(unit: ReportSearchUnit) -> ColumnElement:
    # NOTE: plainto_tsquery makes an AND of the lexemes to_tsvector makes of the same text, so this array holds the prefilter's words for the unit
    return reduce(
        lambda left, right: left.op("||")(right),
        [
            func.tsvector_to_array(
                func.to_tsvector(TEXT_SEARCH_CONFIGURATION, literal(plain_text, Text))
            )
            for plain_text in _get_plain_texts(unit)
        ],
    )


def _get_excluded_word_units(group: ReportSearchGroup) -> list[ReportSearchUnit]:
    return [unit for unit in group.excluded_units if not unit.is_paragraph_scoped]


def _get_found_words(
    group: ReportSearchGroup,
    is_word_table_prefilter: bool,
    filtered_facts: Optional[CTE] = None,
) -> Subquery:
    found_word = (
        func.unnest(
            col(ReportSearchWord.report_ids), col(ReportSearchWord.mention_counts)
        )
        .table_valued("report_id", "mention_count")
        .render_derived(name=_FOUND_WORD_ALIAS)
    )
    columns: list[ColumnElement] = []
    lexeme_sets = _get_unit_lexeme_sets(group)
    if is_word_table_prefilter:
        lexeme_sets = list(
            dict.fromkeys(
                [
                    *lexeme_sets,
                    *[unit.lexemes for unit in _get_excluded_word_units(group)],
                ]
            )
        )
    spelling_lexeme_sets = {
        form_unit.lexemes
        for unit in group.positive_units
        for form_unit in unit.form_units
    }
    for lexemes in lexeme_sets:
        # NOTE: one spelling among several counts the mentions of its rarest word, so "well-being" adds the reports' mentions of the compound and not of "well"
        mention_aggregate = func.min if lexemes in spelling_lexeme_sets else func.max
        is_unit_word = col(ReportSearchWord.lexeme) == any_(_get_lexeme_array(lexemes))
        columns.append(
            func.count()
            .filter(is_unit_word)
            .label(_get_word_column_label(lexemes, _FOUND_WORDS_KIND))
        )
        columns.append(
            mention_aggregate(found_word.c.mention_count)
            .filter(is_unit_word)
            .label(_get_word_column_label(lexemes, _FOUND_MENTIONS_KIND))
        )
    fetched_lexemes: ColumnElement = _get_lexeme_array(
        tuple(sorted({lexeme for lexemes in lexeme_sets for lexeme in lexemes}))
    )
    if is_word_table_prefilter:
        plain_texts_to_unit = {
            _get_plain_texts(form_unit): form_unit
            for unit in group.positive_units
            for form_unit in get_form_units(unit)
        }
        for plain_texts, unit in plain_texts_to_unit.items():
            plain_lexeme_array = _get_plain_lexeme_array(unit)
            columns.append(
                func.count()
                .filter(col(ReportSearchWord.lexeme) == any_(plain_lexeme_array))
                .label(_get_word_column_label(plain_texts, _FOUND_PLAIN_KIND))
            )
            fetched_lexemes = fetched_lexemes.op("||")(plain_lexeme_array)
    statement = (
        select(found_word.c.report_id, *columns)
        .select_from(ReportSearchWord)
        .join(found_word, literal(True))
        .where(col(ReportSearchWord.lexeme) == any_(fetched_lexemes))
    )
    if filtered_facts is not None:
        # NOTE: a report outside the filters is dropped before the word counts are grouped, so the group-by sees the filtered reports and not every report that holds the word
        statement = statement.where(
            found_word.c.report_id.in_(select(filtered_facts.c.report_id))
        )
    return statement.group_by(found_word.c.report_id).subquery(
        _FOUND_WORDS_SUBQUERY_NAME
    )


def _get_plain_unit_match(
    unit: ReportSearchUnit, found_words: Subquery
) -> ColumnElement:
    if unit.form_units != ():
        return or_(
            *[
                _get_plain_unit_match(form_unit, found_words)
                for form_unit in unit.form_units
            ]
        )
    plain_lexeme_array = _get_plain_lexeme_array(unit)
    plain_word = func.unnest(plain_lexeme_array).column_valued(_PLAIN_WORD_ALIAS)
    distinct_word_count = select(
        func.count(func.distinct(plain_word))
    ).scalar_subquery()
    return (
        func.coalesce(
            found_words.c[
                _get_word_column_label(_get_plain_texts(unit), _FOUND_PLAIN_KIND)
            ],
            _NO_FOUND_WORDS,
        )
        == distinct_word_count
    )


def _get_prefilter_from_counts(
    group: ReportSearchGroup,
    found_words: Subquery,
    max_prefilter_combination_count: int,
) -> ColumnElement:
    filters: list[ColumnElement] = []
    if group.counted_units != ():
        present_unit_count = reduce(
            lambda left, right: left + right,
            [
                cast(_get_plain_unit_match(unit, found_words), Integer)
                for unit in group.counted_units
            ],
        )
        is_any_unit_enough = (
            group.min_counted_unit_count == _ONE_FOUND_UNIT
            or comb(len(group.counted_units), group.min_counted_unit_count)
            > max_prefilter_combination_count
        )
        min_present_unit_count = (
            _ONE_FOUND_UNIT if is_any_unit_enough else group.min_counted_unit_count
        )
        filters.append(present_unit_count >= min_present_unit_count)
    filters.extend(
        _get_plain_unit_match(unit, found_words) for unit in group.required_units
    )
    filters.extend(
        not_(
            func.coalesce(
                found_words.c[_get_word_column_label(unit.lexemes, _FOUND_WORDS_KIND)],
                _NO_FOUND_WORDS,
            )
            == len(unit.lexemes)
        )
        for unit in _get_excluded_word_units(group)
    )
    return and_(*filters)


def _is_word_list_wildcard_unit(unit: ReportSearchUnit) -> bool:
    if len(unit.terms) != 1 or unit.proximities != ():
        return False
    term = unit.terms[0]
    if not term.is_wildcard:
        return False
    word = term.words[0]
    root = get_wildcard_root(term)
    return (
        word.isascii()
        and all(
            character.isalnum() or character in _WILDCARD_MARKS for character in word
        )
        and root.isascii()
        and root.isalnum()
        and not is_wildcard_matching_stop_word(term)
    )


def _get_word_list_wildcard_units(
    group: ReportSearchGroup, membership_ids: Optional[list[int]]
) -> list[ReportSearchUnit]:
    # NOTE: a group reads the word list only when every wildcard in it is one the list answers; a wildcard beside a connector, with a mark inside a word, or whose root reads a stop word keeps the whole group on the report vector and the paragraph check, and so does a person's search, which counts only that member's paragraphs; plain words beside the wildcard are fine when it is the only required word and nothing is left out, because their word rows narrow the check; two wildcards, a phrase, a required or left-out word keep the report vector
    if (
        membership_ids is not None
        or group.is_word_list_skipped
        or (
            group.counted_units != ()
            and (
                group.excluded_units != ()
                or len(group.required_units) != 1
                or any(unit.is_paragraph_scoped for unit in group.counted_units)
            )
        )
    ):
        return []
    wildcard_units = [
        unit
        for unit in (*group.required_units, *group.excluded_units)
        if any(term.is_wildcard for term in unit.terms)
    ]
    if not all(_is_word_list_wildcard_unit(unit) for unit in wildcard_units):
        return []
    if any(unit not in wildcard_units for unit in group.required_units):
        return []
    return list(group.required_units)


def _is_wildcard_beside_plain_words(
    group: ReportSearchGroup, membership_ids: Optional[list[int]]
) -> bool:
    return (
        group.counted_units != ()
        and _get_word_list_wildcard_units(group, membership_ids) != []
    )


def _get_wildcard_word_pattern_filters(unit: ReportSearchUnit) -> list[ColumnElement]:
    root = get_wildcard_root(unit.terms[0]).lower()
    root_end = root[:-1] + chr(ord(root[-1]) + 1)
    word = col(ReportSearchWildcardWord.word)
    return [
        word >= literal(root, Text),
        word < literal(root_end, Text),
        *get_report_search_unit_text_filters(
            unit,
            word,  # pyright: ignore[reportArgumentType]
        ),
    ]


def _get_wildcard_word_prefilter(unit: ReportSearchUnit) -> ColumnElement:
    return func.to_tsvector(
        TEXT_SEARCH_CONFIGURATION, col(ReportSearchWildcardWord.word)
    ).op("@@", return_type=Boolean)(get_report_search_unit_tsquery(unit))


def _get_wildcard_word_filters(unit: ReportSearchUnit) -> list[ColumnElement]:
    return [
        *_get_wildcard_word_pattern_filters(unit),
        _get_wildcard_word_prefilter(unit),
    ]


def _get_wildcard_word_report_ids(
    unit: ReportSearchUnit,
    listed_ids: ColumnElement,
    report_ids: Optional[list[int]],
    candidate_report_ids: Optional[Select] = None,
) -> Select:
    # NOTE: the only read of the wildcard word list: the reports listed under each word that the unit's own prefilter and pattern accept, in the word's ascending range; the Ministry, Act and asked-by ids filter here, never on report, where Postgres would probe every listed id again for each row
    listed_report = (
        func.unnest(listed_ids)
        .table_valued("report_id")
        .render_derived(name=_LISTED_REPORT_ALIAS)
    )
    statement = (
        select(listed_report.c.report_id)
        .select_from(ReportSearchWildcardWord)
        .join(listed_report, literal(True))  # pyright: ignore[reportArgumentType]
        .where(*_get_wildcard_word_filters(unit))
    )
    if report_ids is not None:
        # NOTE: the ids are written into the statement, not passed as a parameter, because after five runs the driver prepares the statement and Postgres may plan it for any list, which scans the whole list for each listed report and took 10 to 18 s on a Ministry search in about 40 of 100 runs; the ids are integers from the database
        statement = statement.where(
            listed_report.c.report_id
            == any_(
                literal_column(
                    f"ARRAY[{','.join(str(int(report_id)) for report_id in report_ids)}]::integer[]"
                )
            )
        )
    if candidate_report_ids is not None:
        statement = statement.where(listed_report.c.report_id.in_(candidate_report_ids))
    return statement.distinct()


def _get_wildcard_listing_counts(unit: ReportSearchUnit) -> Select:
    # NOTE: how many report listings the accepted words hold apart from a mark and beside one, counted from the array lengths without reading the ids, and how many words fit the pattern but fail the prefilter on their own; the old read asks the prefilter of the whole paragraph, so two words of one paragraph (capabilities and capability-building) can pass it together where capability alone cannot, and the list drops that report
    prefilter = _get_wildcard_word_prefilter(unit)
    return select(
        func.coalesce(
            func.sum(func.cardinality(col(ReportSearchWildcardWord.clean_ids))).filter(
                prefilter
            ),
            0,
        ),
        func.coalesce(
            func.sum(func.cardinality(col(ReportSearchWildcardWord.other_ids))).filter(
                prefilter
            ),
            0,
        ),
        func.count().filter(not_(prefilter)),
    ).where(*_get_wildcard_word_pattern_filters(unit))


def _get_checked_gap_report_ids(
    unit: ReportSearchUnit, gap: CompoundSelect, report_filters: list[ColumnElement]
) -> Select:
    # NOTE: the reports a word holds only beside a mark are checked against today's own paragraph and title rules in one statement, by the paragraph index on the listed ids, not one report at a time; the search's report filters cut the gap first, so a narrow filter leaves almost nothing to check
    gap_report_ids = gap.subquery()
    narrowed_statement = select(gap_report_ids.c.report_id).join(
        ReportSearch,
        col(ReportSearch.report_id) == gap_report_ids.c.report_id,
    )
    if report_filters:
        narrowed_statement = narrowed_statement.join(
            Report, col(Report.id) == gap_report_ids.c.report_id
        ).where(*report_filters)
    narrowed = narrowed_statement.where(
        ReportSearch.search_tsv.op("@@")(get_report_search_unit_plain_tsquery(unit))
    ).subquery()
    # NOTE: the cast keeps ANY in its array form; a bare ANY over a subquery compares each row to the whole list
    gap_array = cast(
        select(func.array_agg(narrowed.c.report_id)).scalar_subquery(),
        ARRAY(Integer),
    )
    paragraph_ids = select(Speech.report_id).where(
        Speech.report_id == func.any(gap_array),
        *get_report_search_unit_paragraph_filters(
            unit,
            Speech.transcript_tsv,  # pyright: ignore[reportArgumentType]
            Speech.transcript,  # pyright: ignore[reportArgumentType]
        ),
    )
    title_ids = select(Report.id).where(
        Report.id == func.any(gap_array),
        Report.title_tsv.op("@@")(get_report_search_unit_tsquery(unit)),
        *get_report_search_unit_text_filters(
            unit,
            Report.title,  # pyright: ignore[reportArgumentType]
        ),
    )
    return union(paragraph_ids, title_ids)  # pyright: ignore[reportReturnType]


def _get_wildcard_report_ids(
    unit: ReportSearchUnit,
    report_ids: Optional[list[int]],
    report_filters: list[ColumnElement],
    candidate_report_ids: Optional[Select] = None,
) -> Select:
    clean_ids = _get_wildcard_word_report_ids(
        unit,
        col(ReportSearchWildcardWord.clean_ids),  # pyright: ignore[reportArgumentType]
        report_ids,
    )
    # NOTE: only the reports beside a mark are cut to the candidates, because that is the list the paragraph check reads; the reports where the word stands plain cost no check
    other_ids = _get_wildcard_word_report_ids(
        unit,
        col(ReportSearchWildcardWord.other_ids),  # pyright: ignore[reportArgumentType]
        report_ids,
        candidate_report_ids,
    )
    return union(  # pyright: ignore[reportReturnType]
        clean_ids,
        _get_checked_gap_report_ids(
            unit, except_(other_ids, clean_ids), report_filters
        ),
    )


def _get_wildcard_candidates(
    group: ReportSearchGroup,
    wildcard_units: list[ReportSearchUnit],
    report_filters: list[ColumnElement],
    report_ids: Optional[list[int]],
    max_prefilter_combination_count: int,
    is_word_row_read: bool,
) -> Subquery:
    wildcard_report_ids = (
        _get_wildcard_report_ids(wildcard_units[0], report_ids, report_filters)
        if len(wildcard_units) == 1
        else intersect(
            *[
                _get_wildcard_report_ids(unit, report_ids, report_filters)
                for unit in wildcard_units
            ]
        )
    ).subquery()
    other_group = replace(
        group,
        required_units=tuple(
            unit for unit in group.required_units if unit not in wildcard_units
        ),
    )
    statement = (
        select(  # pyright: ignore[reportCallIssue]
            wildcard_report_ids.c.report_id,
            ReportSearch.character_count,
            Report.title_tsv,
            Report.title,
            Report.sitting_date,
        )
        .select_from(wildcard_report_ids)
        .join(ReportSearch, ReportSearch.report_id == wildcard_report_ids.c.report_id)
        .join(Report, Report.id == wildcard_report_ids.c.report_id)
        .where(
            *_get_report_vector_filters(other_group, max_prefilter_combination_count)
        )
        .where(*report_filters)
    )
    if not is_word_row_read:
        return (
            statement.add_columns(
                _get_found_vector(
                    ReportSearch.search_tsv,  # pyright: ignore[reportArgumentType]
                    _get_group_lexemes(group),
                ).label(_FOUND_VECTOR_COLUMN)
            )
            .offset(0)
            .subquery()
        )
    lexeme_sets = _get_unit_lexeme_sets(group)
    if lexeme_sets != []:
        found_words = _get_found_words(group, is_word_table_prefilter=False)
        statement = statement.add_columns(
            *[
                found_words.c[_get_word_column_label(lexemes, kind)]
                for lexemes in lexeme_sets
                for kind in (_FOUND_WORDS_KIND, _FOUND_MENTIONS_KIND)
            ]
        ).outerjoin(
            found_words, found_words.c.report_id == wildcard_report_ids.c.report_id
        )
    return statement.offset(0).subquery()


def _get_wildcard_beside_plain_words_candidates(
    group: ReportSearchGroup, wildcard_unit: ReportSearchUnit, filtered_facts: CTE
) -> Subquery:
    found_words = _get_found_words(
        group, is_word_table_prefilter=False, filtered_facts=filtered_facts
    )
    plain_candidates = (
        select(  # pyright: ignore[reportCallIssue]
            found_words.c.report_id,
            filtered_facts.c.character_count,
            filtered_facts.c.title_tsv,
            filtered_facts.c.title,
            filtered_facts.c.sitting_date,
            *[
                found_words.c[_get_word_column_label(lexemes, kind)]
                for lexemes in _get_unit_lexeme_sets(group)
                for kind in (_FOUND_WORDS_KIND, _FOUND_MENTIONS_KIND)
            ],
        )
        .select_from(found_words)
        .join(filtered_facts, filtered_facts.c.report_id == found_words.c.report_id)
        .where(
            _get_found_unit_count(group, found_words, None, [], True)
            >= group.min_counted_unit_count
        )
        .cte()
        .prefix_with("MATERIALIZED")
    )
    wildcard_report_ids = _get_wildcard_report_ids(
        wildcard_unit, None, [], select(plain_candidates.c.report_id)
    ).subquery()
    return (
        select(*plain_candidates.c)
        .select_from(plain_candidates)
        .join(
            wildcard_report_ids,
            wildcard_report_ids.c.report_id == plain_candidates.c.report_id,
        )
        .offset(0)
        .subquery()
    )


def _get_candidates(
    group: ReportSearchGroup,
    membership_ids: Optional[list[int]],
    report_filters: list[ColumnElement],
    excluded_report_ids: list[int],
    filtered_facts: Optional[CTE],
    report_ids: Optional[list[int]],
    max_prefilter_combination_count: int,
    is_word_row_read: bool,
) -> Subquery:
    # NOTE: OFFSET 0 keeps the subquery whole, so word counts or found vectors are built once per report rather than in every check that reads them
    if membership_ids is not None:
        report_vector_filters = _get_member_report_vector_filters(
            group, report_ids, max_prefilter_combination_count
        )
        member_paragraphs = _get_member_paragraphs(group, membership_ids)
        statement = (
            select(  # pyright: ignore[reportCallIssue]
                member_paragraphs.c.report_id,
                Report.title_tsv,
                Report.title,
                Report.sitting_date,
                member_paragraphs.c.found,
            )
            .select_from(member_paragraphs)
            .join(ReportSearch, ReportSearch.report_id == member_paragraphs.c.report_id)
            .join(Report, Report.id == member_paragraphs.c.report_id)
            .where(*report_vector_filters)
            .where(*report_filters, *_get_report_id_filters(report_ids))
            .offset(0)
        )
        return statement.subquery()
    wildcard_units = _get_word_list_wildcard_units(group, membership_ids)
    if filtered_facts is not None and _is_wildcard_beside_plain_words(
        group, membership_ids
    ):
        return _get_wildcard_beside_plain_words_candidates(
            group, wildcard_units[0], filtered_facts
        )
    if wildcard_units != []:
        return _get_wildcard_candidates(
            group,
            wildcard_units,
            report_filters,
            report_ids,
            max_prefilter_combination_count,
            is_word_row_read,
        )
    if not is_word_row_read:
        # NOTE: Postgres estimates about 100 rows for unnest(report_ids) on report_search_word and probes report_search and report once per listed report before a filter cuts them, which slows narrow filters and times out on ministries, so a filtered search reads report_search directly
        report_vector_filters = _get_report_vector_filters(
            group, max_prefilter_combination_count
        )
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
                ).label(_FOUND_VECTOR_COLUMN),
            )
            .join(Report, Report.id == ReportSearch.report_id)
            .where(*report_vector_filters)
            .where(*report_filters, *_get_report_id_filters(report_ids))
            .offset(0)
        )
        return statement.subquery()
    lexeme_sets = _get_unit_lexeme_sets(group)
    if _is_word_table_prefilter(group) and filtered_facts is not None:
        found_words = _get_found_words(
            group, is_word_table_prefilter=True, filtered_facts=filtered_facts
        )
        statement = (
            select(  # pyright: ignore[reportCallIssue]
                found_words.c.report_id,
                filtered_facts.c.character_count,
                filtered_facts.c.title_tsv,
                filtered_facts.c.title,
                filtered_facts.c.sitting_date,
                *[
                    found_words.c[_get_word_column_label(lexemes, kind)]
                    for lexemes in lexeme_sets
                    for kind in (_FOUND_WORDS_KIND, _FOUND_MENTIONS_KIND)
                ],
            )
            .select_from(found_words)
            .join(filtered_facts, filtered_facts.c.report_id == found_words.c.report_id)
            .where(
                _get_prefilter_from_counts(
                    group, found_words, max_prefilter_combination_count
                )
            )
            .offset(0)
        )
        return statement.subquery()
    if _is_word_table_prefilter(group):
        found_words = _get_found_words(group, is_word_table_prefilter=True)
        # NOTE: adding zero hides report_id from the index, so Postgres reads the narrow fact view once and matches it in memory instead of probing report_search and report for every report that holds a word
        statement = (
            select(  # pyright: ignore[reportCallIssue]
                found_words.c.report_id,
                ReportSearchFact.character_count,
                ReportSearchFact.title_tsv,
                ReportSearchFact.title,
                ReportSearchFact.sitting_date,
                *[
                    found_words.c[_get_word_column_label(lexemes, kind)]
                    for lexemes in lexeme_sets
                    for kind in (_FOUND_WORDS_KIND, _FOUND_MENTIONS_KIND)
                ],
            )
            .select_from(found_words)
            .join(
                ReportSearchFact,
                col(ReportSearchFact.report_id) + 0 == found_words.c.report_id,
            )
            .where(
                _get_prefilter_from_counts(
                    group, found_words, max_prefilter_combination_count
                )
            )
            .where(*_get_report_fact_filters(excluded_report_ids))
            .offset(0)
        )
        return statement.subquery()
    report_vector_filters = _get_report_vector_filters(
        group, max_prefilter_combination_count
    )
    statement = (
        select(  # pyright: ignore[reportCallIssue]
            ReportSearch.report_id,
            ReportSearch.character_count,
            Report.title_tsv,
            Report.title,
            Report.sitting_date,
        )
        .join(Report, Report.id == ReportSearch.report_id)
        .where(*report_vector_filters)
        .where(*report_filters)
    )
    if lexeme_sets != []:
        found_words = _get_found_words(group, is_word_table_prefilter=False)
        statement = statement.add_columns(
            *[
                found_words.c[_get_word_column_label(lexemes, kind)]
                for lexemes in lexeme_sets
                for kind in (_FOUND_WORDS_KIND, _FOUND_MENTIONS_KIND)
            ]
        ).outerjoin(found_words, found_words.c.report_id == ReportSearch.report_id)
    return statement.offset(0).subquery()


def _get_title_match(unit: ReportSearchUnit, candidates: Subquery) -> ColumnElement:
    return and_(
        candidates.c.title_tsv.op("@@")(get_report_search_unit_tsquery(unit)),
        *get_report_search_unit_text_filters(unit, candidates.c.title),
        *get_report_search_unit_held_words_filters(
            unit, candidates.c.title_tsv, candidates.c.title
        ),
    )


def _get_paragraph_match(
    unit: ReportSearchUnit,
    candidates: Subquery,
    membership_ids: Optional[list[int]],
    speech_report_filters: list[ColumnElement],
) -> ColumnElement:
    # NOTE: a report id that is NULL would turn NOT IN into NULL and drop every report, so the paragraphs outside a report are left out
    filters = [
        col(Speech.report_id).is_not(None),
        *get_report_search_unit_paragraph_filters(
            unit,
            Speech.transcript_tsv,  # pyright: ignore[reportArgumentType]
            Speech.transcript,  # pyright: ignore[reportArgumentType]
        ),
        *speech_report_filters,
    ]
    if membership_ids is not None:
        filters.append(col(Speech.speaker_id).in_(membership_ids))
    # NOTE: one pass over the paragraph index for every candidate, not one probe per report
    return candidates.c.report_id.in_(select(Speech.report_id).where(*filters))


def _get_unit_match(
    unit: ReportSearchUnit,
    candidates: Subquery,
    membership_ids: Optional[list[int]],
    speech_report_filters: list[ColumnElement],
    is_word_row_read: bool,
) -> ColumnElement:
    if unit.form_units != ():
        return or_(
            *[
                _get_unit_match(
                    form_unit,
                    candidates,
                    membership_ids,
                    speech_report_filters,
                    is_word_row_read,
                )
                for form_unit in unit.form_units
            ]
        )
    if not unit.is_paragraph_scoped:
        if is_word_row_read:
            return func.coalesce(
                candidates.c[_get_word_column_label(unit.lexemes, _FOUND_WORDS_KIND)],
                _NO_FOUND_WORDS,
            ) == len(unit.lexemes)
        return candidates.c.found.op("@@")(get_report_search_unit_tsquery(unit))
    if membership_ids is not None:
        return _get_paragraph_match(
            unit, candidates, membership_ids, speech_report_filters
        )
    return or_(
        _get_title_match(unit, candidates),
        _get_paragraph_match(unit, candidates, None, speech_report_filters),
    )


def _get_found_unit_count(
    group: ReportSearchGroup,
    candidates: Subquery,
    membership_ids: Optional[list[int]],
    speech_report_filters: list[ColumnElement],
    is_word_row_read: bool,
) -> ColumnElement:
    if group.counted_units == ():
        return literal(_NO_FOUND_UNITS)
    return reduce(
        lambda left, right: left + right,
        [
            cast(
                _get_unit_match(
                    unit,
                    candidates,
                    membership_ids,
                    speech_report_filters,
                    is_word_row_read,
                ),
                Integer,
            )
            for unit in group.counted_units
        ],
    )


def _get_excluded_unit_match(
    unit: ReportSearchUnit,
    candidates: Subquery,
    report_ids: Optional[list[int]],
    speech_report_filters: list[ColumnElement],
    is_word_list_read: bool,
) -> ColumnElement:
    if is_word_list_read:
        return candidates.c.report_id.in_(
            _get_wildcard_report_ids(unit, report_ids, [])
        )
    return or_(
        _get_title_match(unit, candidates),
        _get_paragraph_match(unit, candidates, None, speech_report_filters),
    )


# NOTE: an excluded phrase counts whoever spoke it, so without this Postgres reads every paragraph on record that holds its words, and "the minister" alone is in over 100,000; only a report where the member used a searched word, on the Ministry, Act or asked-by list if there is one, can match
def _get_member_report_filters(
    group: ReportSearchGroup,
    membership_ids: Optional[list[int]],
    report_ids: Optional[list[int]],
) -> list[ColumnElement]:
    if membership_ids is None or group.positive_units == ():
        return []
    member_speech = aliased(Speech)
    filters = [
        col(member_speech.speaker_id).in_(membership_ids),
        col(member_speech.report_id).is_not(None),
        get_report_search_match(
            member_speech.transcript_tsv,  # pyright: ignore[reportArgumentType]
            get_report_search_any_unit_tsquery(group.positive_units),
            group.positive_units,
        ),
    ]
    if report_ids is not None:
        filters.append(
            col(member_speech.report_id) == any_(literal(report_ids, ARRAY(Integer)))
        )
    member_report_ids = (
        select(member_speech.report_id).distinct().where(*filters).scalar_subquery()
    )
    return [col(Speech.report_id) == any_(func.array(member_report_ids))]


def _get_match_filters(
    group: ReportSearchGroup,
    candidates: Subquery,
    membership_ids: Optional[list[int]],
    report_ids: Optional[list[int]],
    speech_report_filters: list[ColumnElement],
    is_word_row_read: bool,
) -> list[ColumnElement]:
    wildcard_units = _get_word_list_wildcard_units(group, membership_ids)
    # NOTE: a wildcard the word list answered is already what the candidates are, so only the other required words are checked here; a group that skips the check keeps every candidate that holds the words, for the caller to check on the reports it reads
    required_unit_matches = [
        _get_unit_match(
            unit,
            candidates,
            membership_ids,
            speech_report_filters,
            is_word_row_read,
        )
        for unit in group.required_units
        if unit not in wildcard_units and not group.is_required_wording_check_skipped
    ]
    if membership_ids is not None and report_ids is not None:
        # NOTE: with a person and a Ministry, Act or asked-by list, Postgres expects a report or two and reads the member's paragraphs again for each one it finds; IS TRUE keeps the check from becoming that join, so the paragraphs are read once
        required_unit_matches = [match.is_(True) for match in required_unit_matches]
    excluded_paragraph_filters = [
        *speech_report_filters,
        *_get_member_report_filters(group, membership_ids, report_ids),
    ]
    return [
        *required_unit_matches,
        # NOTE: an excluded phrase or connector leaves out a report that holds it in any paragraph or the title, whoever spoke it
        *[
            not_(
                _get_excluded_unit_match(
                    unit,
                    candidates,
                    report_ids,
                    excluded_paragraph_filters,
                    wildcard_units != [] and _is_word_list_wildcard_unit(unit),
                )
            )
            for unit in group.excluded_units
            if unit.is_paragraph_scoped
        ],
        *(
            [
                _get_found_unit_count(
                    group,
                    candidates,
                    membership_ids,
                    speech_report_filters,
                    is_word_row_read,
                )
                >= group.min_counted_unit_count
            ]
            if group.counted_units != ()
            else []
        ),
    ]


def _get_report_search_figures(max_character_count: int, is_word_row_read: bool) -> CTE:
    # NOTE: the two totals of a search whose candidates all come from the word rows are read from the fact view, so the whole search reads one narrow view and not report_search again
    character_count = (
        ReportSearchFact.character_count
        if is_word_row_read
        else ReportSearch.character_count
    )
    return (
        select(
            func.count().label("report_count"),
            func.avg(func.least(character_count, max_character_count)).label(
                "mean_character_count"
            ),
        )
        .cte("report_search_figures")
        .prefix_with("MATERIALIZED")
    )


# NOTE: how often a report holds one spelling: the positions of its rarest word, and none unless it holds them all
def _get_spelling_position_count(
    unit: ReportSearchUnit, candidates: Subquery, is_word_row_read: bool
) -> ColumnElement:
    if is_word_row_read:
        is_spelling_found = func.coalesce(
            candidates.c[_get_word_column_label(unit.lexemes, _FOUND_WORDS_KIND)],
            _NO_FOUND_WORDS,
        ) == len(unit.lexemes)
        return case(
            (
                is_spelling_found,
                candidates.c[
                    _get_word_column_label(unit.lexemes, _FOUND_MENTIONS_KIND)
                ],
            ),
            else_=_NO_POSITIONS,
        )
    found_lexeme = (
        func.unnest(candidates.c.found)
        .table_valued("lexeme", "positions", "weights")
        .alias()
    )
    return (
        select(
            case(
                (
                    func.count() == len(unit.lexemes),
                    func.min(func.cardinality(found_lexeme.c.positions)),
                ),
                else_=_NO_POSITIONS,
            )
        )
        .select_from(found_lexeme)
        .where(found_lexeme.c.lexeme == any_(_get_lexeme_array(unit.lexemes)))
        .scalar_subquery()
    )


# NOTE: a checked spelling is stored under a stem other words share, so "organization" would count every organ a report mentions; it counts once, unless the title prints one of its words and so shows what the report is about
def _get_capped_position_count(
    unit: ReportSearchUnit, candidates: Subquery, is_word_row_read: bool
) -> ColumnElement:
    position_count = _get_spelling_position_count(unit, candidates, is_word_row_read)
    if unit.terms[0].held_words_pattern == "":
        return position_count
    return case(
        (_get_title_match(unit, candidates), position_count),
        else_=func.least(position_count, _CHECKED_SPELLING_MENTION_LIMIT),
    )


def _get_position_count(
    unit: ReportSearchUnit,
    candidates: Subquery,
    lexeme_array: ColumnElement,
    is_word_row_read: bool,
) -> ColumnElement:
    if unit.form_units != ():
        return reduce(
            lambda left, right: left + right,
            [
                _get_capped_position_count(form_unit, candidates, is_word_row_read)
                for form_unit in unit.form_units
            ],
        )
    if not is_word_row_read:
        found_lexeme = (
            func.unnest(candidates.c.found)
            .table_valued("lexeme", "positions", "weights")
            .alias()
        )
        return (
            select(func.max(func.cardinality(found_lexeme.c.positions)))
            .select_from(found_lexeme)
            .where(found_lexeme.c.lexeme == any_(lexeme_array))
            .scalar_subquery()
        )
    if unit.lexemes == ():
        return literal(None)
    return candidates.c[_get_word_column_label(unit.lexemes, _FOUND_MENTIONS_KIND)]


def _get_document_frequency(unit: ReportSearchUnit) -> ColumnElement:
    return (
        select(func.coalesce(func.min(ReportSearchWord.report_count), _NO_REPORTS))
        .where(ReportSearchWord.lexeme == any_(_get_lexeme_array(unit.lexemes)))
        .scalar_subquery()
    )


def _get_unit_score(
    unit: ReportSearchUnit,
    candidates: Subquery,
    report_search_figures: CTE,
    term_frequency_saturation: float,
    length_normalization: float,
    title_mention_bonus: int,
    max_character_count: int,
    is_word_row_read: bool,
) -> ColumnElement:
    lexeme_array = _get_lexeme_array(unit.lexemes)
    position_count = _get_position_count(
        unit, candidates, lexeme_array, is_word_row_read
    )
    # NOTE: a word in the title counts as more mentions before saturation, so it lifts a short report more than a long debate
    term_frequency = func.coalesce(position_count, _NO_POSITIONS) + case(
        (_get_title_match(unit, candidates), title_mention_bonus),
        else_=_NO_TITLE_BONUS,
    )
    # NOTE: a word with several spellings is taken to be in as many reports as its commonest one
    document_frequency = (
        func.greatest(
            *[_get_document_frequency(form_unit) for form_unit in unit.form_units]
        )
        if unit.form_units != ()
        else _get_document_frequency(unit)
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
    is_word_row_read: bool,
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
                is_word_row_read,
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
    report_filters: list[ColumnElement],
    excluded_report_ids: list[int],
    filtered_facts: Optional[CTE],
    report_ids: Optional[list[int]],
    speech_report_filters: list[ColumnElement],
    max_prefilter_combination_count: int,
    is_word_row_read: bool,
) -> Select:
    candidates = _get_candidates(
        group,
        membership_ids,
        report_filters,
        excluded_report_ids,
        filtered_facts,
        report_ids,
        max_prefilter_combination_count,
        is_word_row_read,
    )
    return select(candidates.c.report_id, candidates.c.sitting_date).where(
        *_get_match_filters(
            group,
            candidates,
            membership_ids,
            report_ids,
            speech_report_filters,
            is_word_row_read,
        )
    )


# NOTE: a report's score is scaled by the share of the counted words it holds, so a short answer holding the rare words of a long search can rank above a long debate holding more of its common ones
def _get_found_unit_share(
    group: ReportSearchGroup, found_unit_count: ColumnElement
) -> ColumnElement:
    if group.counted_units == ():
        return literal(_FULL_SHARE)
    return cast(found_unit_count, Float) / len(group.counted_units)


def _get_scored_group_report_ids(
    group: ReportSearchGroup,
    membership_ids: Optional[list[int]],
    report_filters: list[ColumnElement],
    excluded_report_ids: list[int],
    filtered_facts: Optional[CTE],
    report_ids: Optional[list[int]],
    report_search_figures: CTE,
    speech_report_filters: list[ColumnElement],
    term_frequency_saturation: float,
    length_normalization: float,
    title_mention_bonus: int,
    max_character_count: int,
    max_prefilter_combination_count: int,
    is_word_row_read: bool,
) -> Select:
    candidates = _get_candidates(
        group,
        membership_ids,
        report_filters,
        excluded_report_ids,
        filtered_facts,
        report_ids,
        max_prefilter_combination_count,
        is_word_row_read,
    )
    match_filters = _get_match_filters(
        group,
        candidates,
        membership_ids,
        report_ids,
        speech_report_filters,
        is_word_row_read,
    )
    if membership_ids is not None:
        candidates = _get_member_matches(candidates, membership_ids, match_filters)
        match_filters = []
    return select(
        candidates.c.report_id,
        candidates.c.sitting_date,
        (
            _get_group_score(
                group,
                candidates,
                report_search_figures,
                term_frequency_saturation,
                length_normalization,
                title_mention_bonus,
                max_character_count,
                is_word_row_read,
            )
            * _get_found_unit_share(
                group,
                _get_found_unit_count(
                    group,
                    candidates,
                    membership_ids,
                    speech_report_filters,
                    is_word_row_read,
                ),
            )
        ).label("score"),
    ).where(*match_filters)


class CRUDReportSearchWord:
    def __init__(self, session: Session):
        self.session = session

    def get_all_lexemes_by_lexemes(self, lexemes: tuple[str, ...]) -> list[str]:
        statement = select(ReportSearchWord.lexeme).where(
            col(ReportSearchWord.lexeme) == any_(_get_lexeme_array(lexemes))
        )
        return list(self.session.exec(statement).all())


class CRUDReportSearchWildcardWord:
    def __init__(self, session: Session):
        self.session = session

    def get_word_to_report_count_by_words(self, words: list[str]) -> dict[str, int]:
        report_count = func.coalesce(
            func.cardinality(col(ReportSearchWildcardWord.clean_ids)), 0
        ) + func.coalesce(func.cardinality(col(ReportSearchWildcardWord.other_ids)), 0)
        statement = select(col(ReportSearchWildcardWord.word), report_count).where(
            col(ReportSearchWildcardWord.word) == any_(literal(words, ARRAY(Text)))
        )
        return dict(self.session.exec(statement).all())


class CRUDReportSearch:
    def __init__(self, session: Session):
        self.session = session

    def _is_word_list_skipped(
        self, group: ReportSearchGroup, membership_ids: Optional[list[int]]
    ) -> bool:
        # NOTE: a root whose reports hold it mostly beside a mark (covid! in COVID-19) leaves the list nothing to answer on its own and every listed report to check, which is slower than the report vector; a root with a word that fits its pattern but fails the prefilter on its own (capabilit! has capability) keeps the report vector too, in a required or an excluded wildcard, because the list would lose or add the reports the old read finds through that word's neighbours
        required_units = _get_word_list_wildcard_units(group, membership_ids)
        if required_units == []:
            return False
        excluded_units = [
            unit
            for unit in group.excluded_units
            if any(term.is_wildcard for term in unit.terms)
        ]
        for unit in (*required_units, *excluded_units):
            clean_count, other_count, unlisted_word_count = self.session.exec(
                _get_wildcard_listing_counts(unit)  # pyright: ignore[reportCallIssue, reportArgumentType]
            ).one()
            if unlisted_word_count > 0:
                return True
            if unit in required_units and other_count > clean_count:
                return True
        return False

    def _get_groups_with_word_list_routing(
        self,
        report_search_groups: tuple[ReportSearchGroup, ...],
        membership_ids: Optional[list[int]],
    ) -> tuple[ReportSearchGroup, ...]:
        return tuple(
            replace(
                group,
                is_word_list_skipped=self._is_word_list_skipped(group, membership_ids),
            )
            for group in report_search_groups
        )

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
        report_type: Optional[SearchReportType],
        membership_ids: Optional[list[int]],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        term_frequency_saturation: float,
        length_normalization: float,
        title_mention_bonus: int,
        max_character_count: int,
        max_prefilter_combination_count: int,
        limit: int,
        offset: int,
    ) -> ReportMatchIds:
        report_filters = _get_report_filters(
            parliament_number,
            date_from,
            date_to,
            report_type,
            excluded_report_ids,
        )
        is_word_row_read = _is_word_row_read(
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            report_ids,
        )
        groups_with_routing = self._get_groups_with_word_list_routing(
            report_search_groups, membership_ids
        )
        filtered_facts = _get_filtered_facts(
            groups_with_routing,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            excluded_report_ids,
            report_ids,
            is_word_row_read,
        )
        speech_report_filters = get_speech_report_filters(
            parliament_number, date_from, date_to, report_type
        )
        group_word_reads = [
            _is_group_word_read(group, membership_ids, is_word_row_read)
            for group in groups_with_routing
        ]
        is_every_group_word_read = all(group_word_reads)
        report_search_figures = _get_report_search_figures(
            max_character_count, is_every_group_word_read
        )
        has_window_count = is_every_group_word_read or membership_ids is not None
        matches = union_all(
            *[
                _get_scored_group_report_ids(
                    group,
                    membership_ids,
                    report_filters,
                    excluded_report_ids,
                    filtered_facts,
                    report_ids,
                    report_search_figures,
                    speech_report_filters,
                    term_frequency_saturation,
                    length_normalization,
                    title_mention_bonus,
                    max_character_count,
                    max_prefilter_combination_count,
                    is_group_word_read,
                )
                for group, is_group_word_read in zip(
                    groups_with_routing, group_word_reads
                )
            ]
        ).subquery()
        # NOTE: a report found by two OR groups keeps its best row
        best_matches = (
            select(
                matches.c.report_id,
                matches.c.sitting_date,
                matches.c.score,
            )
            .distinct(matches.c.report_id)
            .order_by(matches.c.report_id, matches.c.score.desc())
            .subquery()
        )
        ordering = (
            best_matches.c.score.desc(),
            best_matches.c.sitting_date.desc(),
            best_matches.c.report_id,
        )
        if not has_window_count:
            statement = (
                select(best_matches.c.report_id)
                .order_by(*ordering)
                .limit(limit)
                .offset(offset)
            )
            return ReportMatchIds(
                report_ids=list(self.session.exec(statement).all()), match_count=None
            )
        # NOTE: the window count is taken over every matched report before the limit, so a search read from the word rows needs no separate count statement, and a person's search no second pass that pools the member's paragraphs again
        counted_statement = (
            select(
                best_matches.c.report_id,
                func.count().over().label("match_count"),
            )
            .order_by(*ordering)
            .limit(limit)
            .offset(offset)
        )
        rows = self.session.execute(counted_statement).all()
        return ReportMatchIds(
            report_ids=[row.report_id for row in rows],
            match_count=rows[0].match_count
            if rows
            else _get_empty_page_match_count(offset),
        )

    def _get_matches(
        self,
        report_search_groups: tuple[ReportSearchGroup, ...],
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        membership_ids: Optional[list[int]],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        max_prefilter_combination_count: int,
    ) -> Subquery:
        report_filters = _get_report_filters(
            parliament_number,
            date_from,
            date_to,
            report_type,
            excluded_report_ids,
        )
        is_word_row_read = _is_word_row_read(
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            report_ids,
        )
        groups_with_routing = self._get_groups_with_word_list_routing(
            report_search_groups, membership_ids
        )
        filtered_facts = _get_filtered_facts(
            groups_with_routing,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            excluded_report_ids,
            report_ids,
            is_word_row_read,
        )
        speech_report_filters = get_speech_report_filters(
            parliament_number, date_from, date_to, report_type
        )
        group_word_reads = [
            _is_group_word_read(group, membership_ids, is_word_row_read)
            for group in groups_with_routing
        ]
        return union(
            *[
                _get_group_report_ids(
                    group,
                    membership_ids,
                    report_filters,
                    excluded_report_ids,
                    filtered_facts,
                    report_ids,
                    speech_report_filters,
                    max_prefilter_combination_count,
                    is_group_word_read,
                )
                for group, is_group_word_read in zip(
                    groups_with_routing, group_word_reads
                )
            ]
        ).subquery()

    def get_all_report_ids_by_report_search_groups_filtered(
        self,
        report_search_groups: tuple[ReportSearchGroup, ...],
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        membership_ids: Optional[list[int]],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        max_prefilter_combination_count: int,
        sort: SearchSort,
        limit: int,
        offset: int,
    ) -> list[int]:
        matches = self._get_matches(
            report_search_groups,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            excluded_report_ids,
            report_ids,
            max_prefilter_combination_count,
        )
        statement = (
            select(matches.c.report_id)
            .join(Report, col(Report.id) == matches.c.report_id)
            .order_by(
                _get_sitting_date_ordering(sort, matches.c.sitting_date),
                col(Report.printed_place).nulls_last(),
                col(Report.speech_number),
                matches.c.report_id,
            )
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.exec(statement).all())

    # NOTE: the sitting date and report id come from the match itself, so no report row is read; the reports of one sitting are left in id order, for the caller to put in the printed order on the reports it shows
    def get_report_id_to_sitting_date_by_report_search_groups_filtered(
        self,
        report_search_groups: tuple[ReportSearchGroup, ...],
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        membership_ids: Optional[list[int]],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        max_prefilter_combination_count: int,
        sort: SearchSort,
    ) -> dict[int, datetime]:
        matches = self._get_matches(
            report_search_groups,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            excluded_report_ids,
            report_ids,
            max_prefilter_combination_count,
        )
        statement = select(matches.c.report_id, matches.c.sitting_date).order_by(
            _get_sitting_date_ordering(sort, matches.c.sitting_date),
            matches.c.report_id,
        )
        return {
            row.report_id: row.sitting_date
            for row in self.session.execute(statement).all()
        }

    def get_count_by_report_search_groups_filtered(
        self,
        report_search_groups: tuple[ReportSearchGroup, ...],
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        membership_ids: Optional[list[int]],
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
        )
        is_word_row_read = _is_word_row_read(
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            report_ids,
        )
        groups_with_routing = self._get_groups_with_word_list_routing(
            report_search_groups, membership_ids
        )
        filtered_facts = _get_filtered_facts(
            groups_with_routing,
            parliament_number,
            date_from,
            date_to,
            report_type,
            membership_ids,
            excluded_report_ids,
            report_ids,
            is_word_row_read,
        )
        speech_report_filters = get_speech_report_filters(
            parliament_number, date_from, date_to, report_type
        )
        group_word_reads = [
            _is_group_word_read(group, membership_ids, is_word_row_read)
            for group in groups_with_routing
        ]
        matching_ids = union(
            *[
                _get_group_report_ids(
                    group,
                    membership_ids,
                    report_filters,
                    excluded_report_ids,
                    filtered_facts,
                    report_ids,
                    speech_report_filters,
                    max_prefilter_combination_count,
                    is_group_word_read,
                )
                for group, is_group_word_read in zip(
                    groups_with_routing, group_word_reads
                )
            ]
        ).limit(limit)
        statement = select(func.count()).select_from(matching_ids.subquery())
        return self.session.exec(statement).one()

    # NOTE: None when more than max_paragraph_count paragraphs hold the phrase (those of the listed reports only when asked, so a filter keeps a rare phrase of common words cheap); otherwise every listed report whose title or paragraphs hold it, found without reading each listed report's paragraphs
    def get_all_report_ids_by_report_ids_and_report_search_unit_if_few_paragraphs(
        self,
        report_ids: list[int],
        unit: ReportSearchUnit,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        max_paragraph_count: int,
        is_listed_reports_only: bool,
    ) -> Optional[list[int]]:
        paragraph_report_ids = self.session.exec(
            select(Speech.report_id)
            .where(
                col(Speech.report_id).is_not(None),
                *get_report_search_unit_paragraph_filters(
                    unit,
                    Speech.transcript_tsv,  # pyright: ignore[reportArgumentType]
                    Speech.transcript,  # pyright: ignore[reportArgumentType]
                ),
                # NOTE: the listed reports already meet every filter, so their read takes the list alone; the speech's own type, dates and Parliament only narrow a read of every paragraph
                *(
                    [col(Speech.report_id) == any_(literal(report_ids, ARRAY(Integer)))]
                    if is_listed_reports_only
                    else get_speech_report_filters(
                        parliament_number, date_from, date_to, report_type
                    )
                ),
            )
            .limit(max_paragraph_count + 1)
        ).all()
        if len(paragraph_report_ids) > max_paragraph_count:
            return None
        candidates = (
            select(  # pyright: ignore[reportCallIssue]
                ReportSearchFact.report_id,
                ReportSearchFact.title_tsv,
                ReportSearchFact.title,
            )
            .where(
                col(ReportSearchFact.report_id)
                == any_(literal(report_ids, ARRAY(Integer)))
            )
            .subquery()
        )
        title_report_ids = self.session.exec(
            select(candidates.c.report_id).where(_get_title_match(unit, candidates))
        ).all()
        return [*paragraph_report_ids, *title_report_ids]  # pyright: ignore[reportReturnType]

    def get_all_report_ids_by_report_ids_and_report_search_unit(
        self, report_ids: list[int], unit: ReportSearchUnit
    ) -> list[int]:
        candidates = (
            select(  # pyright: ignore[reportCallIssue]
                ReportSearchFact.report_id,
                ReportSearchFact.title_tsv,
                ReportSearchFact.title,
            )
            .where(
                col(ReportSearchFact.report_id)
                == any_(literal(report_ids, ARRAY(Integer)))
            )
            .subquery()
        )
        # NOTE: the paragraph read is limited to the listed reports in the statement, so the paragraph index is read for those reports and not for every report that holds the phrase
        paragraph_report_ids = select(Speech.report_id).where(
            col(Speech.report_id) == any_(literal(report_ids, ARRAY(Integer))),
            col(Speech.report_id).is_not(None),
            *get_report_search_unit_paragraph_filters(
                unit,
                Speech.transcript_tsv,  # pyright: ignore[reportArgumentType]
                Speech.transcript,  # pyright: ignore[reportArgumentType]
            ),
        )
        statement = select(candidates.c.report_id).where(
            or_(
                _get_title_match(unit, candidates),
                candidates.c.report_id.in_(paragraph_report_ids),
            )
        )
        return list(self.session.exec(statement).all())
