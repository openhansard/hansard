from dataclasses import replace
from functools import reduce

from sqlalchemy import (
    ColumnElement,
    and_,
    case,
    cast,
    false,
    func,
    literal_column,
    not_,
    or_,
)
from sqlalchemy.dialects.postgresql import TSQUERY

from utils.postgres_regexp import CASE_INSENSITIVE_FLAG
from utils.search_query import (
    ReportSearchUnit,
    SearchQueryExcludedUnit,
    SearchQueryGroup,
    SearchQueryProximity,
    SearchQueryTerm,
    get_exact_form_pattern,
    get_excluded_term_groups,
    get_form_units,
    get_group_websearch_query,
    get_headline_marked_terms,
    get_held_words_pattern,
    get_marking_pattern,
    get_positive_search_query_group,
    get_search_query_groups,
    get_split_phrase_websearch_query,
    get_term_forms,
    get_unquoted_terms,
    get_unquoted_websearch_query,
    get_websearch_query,
    get_wildcard_leading_parts,
    get_wildcard_pattern,
    get_wildcard_root,
    get_wildcard_terms,
    is_capitals_term,
    is_checked_spelling_in_query,
    is_distance_checked_in_query,
    is_quote_in_query,
    is_wildcard_word_in_query,
    is_wildcard_word_in_units,
)

TEXT_SEARCH_CONFIGURATION = literal_column("'english'")
EXACT_TEXT_SEARCH_CONFIGURATION = literal_column("'simple'")
HEADLINE_OPTIONS = "StartSel=<mark>, StopSel=</mark>, MaxWords=35, MinWords=15"
HIGHLIGHT_ALL_OPTIONS = "StartSel=<mark>, StopSel=</mark>, HighlightAll=true"
_WORD_SEPARATOR = " "
_PREFIX_MATCH = ":*"
_MATCH_OPERATOR = "@@"
# NOTE: @@@ is Postgres's other name for @@, which the GIN index serves and neither rum index does; a tsquery that may hold a prefix is written with it, because rum 1.3.15 can crash the whole database on a prefix
_PREFIX_MATCH_OPERATOR = "@@@"
_TSQUERY_OR = " | "
# NOTE: a slash between letters or digits whose run of letters, digits and slashes holds a letter, as in the scraper's search vectors; a run of digits such as 1/2 or 24/7 stays one word
_SLASH_BETWEEN_WORD_CHARACTERS = "(?<=[[:alnum:]])(?<=[[:alpha:]][[:alnum:]/]*)/(?=[[:alnum:]])|(?<=[[:alnum:]])/(?=[[:alnum:]])(?=[[:alnum:]/]*[[:alpha:]])"
_SPLIT_MARK = "\x01"
_SPLIT_SLASH = "/" + _SPLIT_MARK
_ALL_MATCHES_REPLACE_FLAG = "g"
_NO_TEXT = ""


# NOTE: the leading parts stop one letter short of the root, which the root's own prefix already matches, and a part equal to the root's stem becomes the stem's prefix, so negligen! reaches stored neglig
def _get_wildcard_prefilter_tsquery(term: SearchQueryTerm) -> ColumnElement:
    root = get_wildcard_root(term)
    root_prefix_tsquery = func.to_tsquery(
        EXACT_TEXT_SEARCH_CONFIGURATION, root + _PREFIX_MATCH
    ).op("||")(func.to_tsquery(TEXT_SEARCH_CONFIGURATION, root + _PREFIX_MATCH))
    leading_parts = get_wildcard_leading_parts(term)
    if leading_parts == ():
        return root_prefix_tsquery
    return root_prefix_tsquery.op("||")(
        func.ts_rewrite(
            func.to_tsquery(
                EXACT_TEXT_SEARCH_CONFIGURATION, _TSQUERY_OR.join(leading_parts)
            ),
            func.to_tsquery(TEXT_SEARCH_CONFIGURATION, root),
            func.to_tsquery(TEXT_SEARCH_CONFIGURATION, root + _PREFIX_MATCH),
        )
    )


# NOTE: the index holds stems in small letters, so "CASE" brings back every paragraph with case, cases or cased; a plain LIKE for the capitals turns most of those away before the slower pattern runs (5.9 s to 0.8 s over 141,522 made-up paragraphs). It is LIKE and not strpos() > 0, because Postgres costs that as two operations and runs it after the pattern
def _get_exact_form_match(
    term: SearchQueryTerm, text_column: ColumnElement
) -> ColumnElement:
    pattern = get_exact_form_pattern(term.words)
    if not is_capitals_term(term.words):
        return text_column.regexp_match(pattern, flags=CASE_INSENSITIVE_FLAG)
    return and_(
        text_column.contains(term.words[0]),
        text_column.regexp_match(pattern),
    )


def _get_wildcard_text_check(
    term: SearchQueryTerm, text_column: ColumnElement
) -> ColumnElement:
    return text_column.regexp_match(
        get_wildcard_pattern(term), flags=CASE_INSENSITIVE_FLAG
    )


def _get_wildcard_match(
    term: SearchQueryTerm, tsv_column: ColumnElement, text_column: ColumnElement
) -> ColumnElement:
    return and_(
        tsv_column.op(_PREFIX_MATCH_OPERATOR)(_get_wildcard_prefilter_tsquery(term)),
        _get_wildcard_text_check(term, text_column),
    )


def _get_term_tsquery(term: SearchQueryTerm) -> ColumnElement:
    if term.added_terms != ():
        return reduce(
            lambda left, right: left.op("||")(right),
            [_get_term_tsquery(form) for form in get_term_forms(term)],
        )
    if term.is_wildcard:
        return _get_wildcard_prefilter_tsquery(term)
    if term.split_words != ():
        return func.websearch_to_tsquery(
            TEXT_SEARCH_CONFIGURATION, _WORD_SEPARATOR.join(term.words)
        ).op("||")(
            func.websearch_to_tsquery(
                TEXT_SEARCH_CONFIGURATION, get_split_phrase_websearch_query(term)
            )
        )
    return func.websearch_to_tsquery(
        TEXT_SEARCH_CONFIGURATION, get_group_websearch_query((term,))
    )


def _get_proximity_side_tsquery(terms: tuple[SearchQueryTerm, ...]) -> ColumnElement:
    return reduce(
        lambda left, right: left.op("||")(right),
        [_get_term_tsquery(term) for term in terms],
    )


# NOTE: a quoted word beside a connector is placed by its stem, and its exact form is checked anywhere in the paragraph, so "housing" /3 policy also matches "houses policy" with a distant "housing", and shares NOT /3 "IPOS" also leaves out "shares in IPOs"; this is rare and accepted
# NOTE: a wildcard word beside a connector is placed by its prefilter, and its text pattern is checked anywhere in the paragraph, so employe! /3 contract also matches "employment contract" with a distant "employees"; accepted as for quoted words, and refused under a negation (is_wildcard_in_negated_proximity_in_query), where the prefilter's width would leave out paragraphs
def _get_proximity_tsquery(proximity: SearchQueryProximity) -> ColumnElement:
    left = _get_proximity_side_tsquery(proximity.left_terms)
    right = _get_proximity_side_tsquery(proximity.right_terms)
    distances = range(1, proximity.distance + 1)
    phrases = [func.tsquery_phrase(left, right, distance) for distance in distances]
    swapped_phrases = (
        []
        if proximity.is_ordered
        else [func.tsquery_phrase(right, left, distance) for distance in distances]
    )
    proximity_tsquery = reduce(
        lambda left_phrase, right_phrase: left_phrase.op("||")(right_phrase),
        [*phrases, *swapped_phrases],
    )
    if proximity.is_negated:
        return func.tsquery_not(proximity_tsquery)
    return proximity_tsquery


def _get_excluded_unit_match_tsquery(
    excluded_unit: SearchQueryExcludedUnit,
) -> ColumnElement:
    return reduce(
        lambda left, right: left.op("&&")(right),
        [
            *[_get_term_tsquery(term) for term in excluded_unit.terms],
            *[
                _get_proximity_tsquery(proximity)
                for proximity in excluded_unit.proximities
            ],
        ],
    )


def _get_group_tsquery(group: SearchQueryGroup) -> ColumnElement:
    other_websearch_query = get_group_websearch_query(
        tuple(
            term
            for term in group.terms
            if term.split_words == () and term.added_terms == ()
        )
    )
    # NOTE: a hyphenated word matches as typed or as its parts in a phrase, and a word with another spelling matches either; each choice is grouped as one operand; the tsquery operators build a tree, so the alternative stays inside the group's AND
    return reduce(
        lambda left, right: left.op("&&")(right),
        [
            *(
                [
                    func.websearch_to_tsquery(
                        TEXT_SEARCH_CONFIGURATION, other_websearch_query
                    )
                ]
                if other_websearch_query != ""
                else []
            ),
            *[
                _get_term_tsquery(term)
                for term in group.terms
                if term.split_words != ()
                or term.added_terms != ()
                or (term.is_wildcard and not term.is_excluded)
            ],
            *[_get_proximity_tsquery(proximity) for proximity in group.proximities],
            *[
                func.tsquery_not(_get_excluded_unit_match_tsquery(excluded_unit))
                for excluded_unit in group.excluded_units
            ],
        ],
    )


def _is_group_read_by_websearch(group: SearchQueryGroup) -> bool:
    return (
        all(
            term.split_words == () and term.added_terms == () and not term.is_wildcard
            for term in group.terms
        )
        and group.proximities == ()
        and group.excluded_units == ()
    )


def get_match_tsquery(query: str) -> ColumnElement:
    search_query_groups = get_search_query_groups(query)
    # NOTE: the query is rebuilt from the parsed groups, so that the match and the rank read it the way the parser does: Postgres reads "housing or -other" as housing OR NOT other, which matches nearly every row, and "a - b" as a without b
    if search_query_groups == () and not is_quote_in_query(query):
        return func.websearch_to_tsquery(TEXT_SEARCH_CONFIGURATION, query)
    if all(_is_group_read_by_websearch(group) for group in search_query_groups):
        return func.websearch_to_tsquery(
            TEXT_SEARCH_CONFIGURATION, get_websearch_query(search_query_groups)
        )
    return reduce(
        lambda left, right: left.op("||")(right),
        [_get_group_tsquery(group) for group in search_query_groups],
    )


def _get_group_without_checked_spellings(
    group: SearchQueryGroup,
) -> SearchQueryGroup:
    return replace(
        group,
        terms=tuple(
            replace(
                term,
                added_terms=tuple(
                    added_term
                    for added_term in term.added_terms
                    if added_term.held_words_pattern == ""
                ),
            )
            for term in group.terms
        ),
    )


def get_rank_tsquery(query: str) -> ColumnElement:
    # NOTE: a checked spelling is left out of the rank, because its stem would rank a paragraph by words the search did not mean, such as every "organ" beside one "organisation"; a paragraph found only by that spelling ranks last
    if is_checked_spelling_in_query(query):
        return _get_positive_match_tsquery(
            tuple(
                _get_group_without_checked_spellings(group)
                for group in get_search_query_groups(query)
            )
        )
    if (
        not is_quote_in_query(query)
        and not is_distance_checked_in_query(query)
        and not is_wildcard_word_in_query(query)
    ):
        return get_match_tsquery(query)
    search_query_groups = get_search_query_groups(query)
    if search_query_groups == ():
        return get_match_tsquery(query)
    unquoted_websearch_query = get_unquoted_websearch_query(search_query_groups)
    # NOTE: quoted words are ranked without their word order, because the rum index returns a phrase's matches in an order that disagrees with their <=> distance, so a phrase's order would depend on the plan; a hyphenated word such as "covid-19" or "well-being" still ranks with its word order, because Postgres turns it into a phrase, while one split into parts such as "Kian-Min" ranks by its hyphenated form alone; distance connectors and wildcard words rank by their words without position, for the same reason
    return reduce(
        lambda left, right: left.op("||")(right),
        [
            *(
                [
                    func.websearch_to_tsquery(
                        TEXT_SEARCH_CONFIGURATION, unquoted_websearch_query
                    )
                ]
                if unquoted_websearch_query != ""
                else []
            ),
            *[
                func.websearch_to_tsquery(
                    TEXT_SEARCH_CONFIGURATION, _WORD_SEPARATOR.join(added_term.words)
                )
                for term in get_unquoted_terms(search_query_groups)
                for added_term in term.added_terms
            ],
            *[
                _get_wildcard_prefilter_tsquery(term)
                for term in get_wildcard_terms(search_query_groups)
            ],
        ],
    )


# NOTE: another spelling whose stem other words share ("organization" is indexed as "organ") counts only where the text holds one of that spelling's words; the word as typed and its other spellings count by their stems
def _get_held_words_filters(
    terms: tuple[SearchQueryTerm, ...],
    tsv_column: ColumnElement,
    text_column: ColumnElement,
) -> list[ColumnElement]:
    return [
        or_(
            *[
                func.ts_match_vq(tsv_column, _get_term_tsquery(form))
                for form in get_term_forms(term)
                if form.held_words_pattern == ""
            ],
            *[
                text_column.regexp_match(
                    get_held_words_pattern(form), flags=CASE_INSENSITIVE_FLAG
                )
                for form in get_term_forms(term)
                if form.held_words_pattern != ""
            ],
        )
        for term in terms
        if not term.is_excluded
        and any(form.held_words_pattern != "" for form in get_term_forms(term))
    ]


def _get_exact_form_filters(
    group: SearchQueryGroup, tsv_column: ColumnElement, text_column: ColumnElement
) -> list[ColumnElement]:
    return [
        *[
            _get_exact_form_match(term, text_column)
            for term in group.terms
            if term.is_quoted and not term.is_excluded
        ],
        *[
            not_(_get_exact_form_match(term, text_column))
            for term in group.terms
            if term.is_quoted and term.is_excluded
        ],
        *[
            _get_wildcard_text_check(term, text_column)
            for term in group.terms
            if term.is_wildcard and not term.is_excluded
        ],
        *[
            not_(_get_wildcard_match(term, tsv_column, text_column))
            for term in group.terms
            if term.is_wildcard and term.is_excluded
        ],
        *_get_held_words_filters(group.terms, tsv_column, text_column),
    ]


def _get_group_match(
    group: SearchQueryGroup, tsv_column: ColumnElement, text_column: ColumnElement
) -> ColumnElement:
    # NOTE: the function form of @@, because as a second @@ beside the whole query's, Postgres hands the rum index both in one scan, and rum 1.3.15 drops matches when one of them is a phrase; a function call is never an index condition, so each group is checked row by row
    return and_(
        func.ts_match_vq(tsv_column, _get_group_tsquery(group)),
        *_get_exact_form_filters(group, tsv_column, text_column),
    )


def _get_positive_match_tsquery(groups: tuple[SearchQueryGroup, ...]) -> ColumnElement:
    return reduce(
        lambda left, right: left.op("||")(right),
        [
            _get_group_tsquery(get_positive_search_query_group(group))
            for group in groups
        ],
    )


def _get_match_operator(is_wildcard_searched: bool) -> str:
    if is_wildcard_searched:
        return _PREFIX_MATCH_OPERATOR
    return _MATCH_OPERATOR


def _is_left_out_word_in_groups(groups: tuple[SearchQueryGroup, ...]) -> bool:
    return _is_negated_proximity_in_groups(groups) or any(
        term.is_excluded for group in groups for term in group.terms
    )


def _is_wildcard_word_in_groups(groups: tuple[SearchQueryGroup, ...]) -> bool:
    return any(term.is_wildcard for group in groups for term in group.terms)


def _get_index_match(
    query: str, tsv_column: ColumnElement, groups: tuple[SearchQueryGroup, ...]
) -> ColumnElement:
    # NOTE: the groups and not the query say whether a wildcard is searched, because an alternative that only leaves words out is dropped, and ("IT" -housing) OR -tax* has no positive word the index holds
    if not _is_wildcard_word_in_groups(groups) or not (
        is_distance_checked_in_query(query) or _is_left_out_word_in_groups(groups)
    ):
        return tsv_column.op(_get_match_operator(is_wildcard_word_in_query(query)))(
            get_match_tsquery(query)
        )
    # NOTE: the index is asked for each positive word once and the whole query is checked row by row, because a stop word beside a left-out word leaves only the exclusion, which nearly every row passes, and a distance repeats both words for every gap and order, and the GIN index reads every copy of a prefix, seconds for two common ones
    # NOTE: the positive words are checked with their distances too, or (of -tax) OR (police /s medi*) would match a row that holds police and medical far apart, which passes the first alternative as !tax
    return and_(
        tsv_column.op(_PREFIX_MATCH_OPERATOR)(_get_words_tsquery(groups)),
        func.ts_match_vq(
            tsv_column,
            _get_positive_match_tsquery(groups).op("&&")(get_match_tsquery(query)),
        ),
    )


def get_match_filter(
    query: str, tsv_column: ColumnElement, text_column: ColumnElement
) -> ColumnElement:
    search_query_groups = get_search_query_groups(query)
    match = _get_index_match(query, tsv_column, search_query_groups)
    if (
        not is_quote_in_query(query)
        and not is_wildcard_word_in_query(query)
        and not any(
            _get_held_words_filters(group.terms, tsv_column, text_column)
            for group in search_query_groups
        )
    ):
        return match
    # NOTE: with one group the group's full-text match is the outer match, and repeating it makes Postgres count its rows twice when it estimates them
    if len(search_query_groups) == 1:
        return and_(
            match,
            *_get_exact_form_filters(search_query_groups[0], tsv_column, text_column),
        )
    # NOTE: the full-text match narrows the rows through the index; each OR group is then checked again, its quoted words as exact forms, because the index only knows stems
    return and_(
        match,
        or_(
            false(),
            *[
                _get_group_match(group, tsv_column, text_column)
                for group in search_query_groups
            ],
        ),
    )


def _get_excluded_term_match(
    term: SearchQueryTerm, tsv_column: ColumnElement, text_column: ColumnElement
) -> ColumnElement:
    if term.is_wildcard:
        return _get_wildcard_match(term, tsv_column, text_column)
    if term.is_quoted:
        return _get_exact_form_match(term, text_column)
    return tsv_column.op("@@")(
        func.websearch_to_tsquery(
            TEXT_SEARCH_CONFIGURATION, _WORD_SEPARATOR.join(term.words)
        )
    )


def get_excluded_words_filters(
    query: str, tsv_column: ColumnElement, text_column: ColumnElement
) -> list[ColumnElement]:
    excluded_term_groups = get_excluded_term_groups(query)
    if excluded_term_groups == ():
        return []
    return [
        or_(
            *[
                and_(
                    *[
                        not_(_get_excluded_term_match(term, tsv_column, text_column))
                        for term in group.terms
                    ],
                    *[
                        not_(
                            tsv_column.op("@@")(
                                _get_excluded_unit_match_tsquery(excluded_unit)
                            )
                        )
                        for excluded_unit in group.excluded_units
                    ],
                )
                for group in excluded_term_groups
            ]
        )
    ]


def _is_negated_proximity_in_groups(groups: tuple[SearchQueryGroup, ...]) -> bool:
    return any(
        group.excluded_units != ()
        or any(proximity.is_negated for proximity in group.proximities)
        for group in groups
    )


# NOTE: each group's words with no connector between them; a connector's words are also the group's own, so this only widens the match
def _get_words_tsquery(groups: tuple[SearchQueryGroup, ...]) -> ColumnElement:
    return reduce(
        lambda left, right: left.op("||")(right),
        [
            _get_group_tsquery(
                SearchQueryGroup(terms=get_positive_search_query_group(group).terms)
            )
            for group in groups
        ],
    )


# NOTE: ts_headline marks the words under a negated connector or a left-out unit too, so trust NOT w/5 charitable would mark charitable, a word the search did not ask for; snippets read the positive groups instead
# NOTE: snippets also drop the distance connectors' phrases, because ts_headline cuts the snippet down to the matched words when its tsquery joins several phrases by OR (hawker /3 rent gave "rent" where hawker /p rent gave 35 words); the words alone give a full snippet around the shortest stretch that holds them all, which is usually the pair the distance check matched
def _get_headline_tsquery(
    query: str, groups: tuple[SearchQueryGroup, ...]
) -> ColumnElement:
    if not _is_negated_proximity_in_groups(groups) and not is_distance_checked_in_query(
        query
    ):
        return get_match_tsquery(query)
    return _get_words_tsquery(groups)


# NOTE: the scraper's search vectors read a slash between letters or digits as a space when the run around it holds a letter, and ts_headline parses the text again, so it is given the text split the same way or it would not mark "Muslim" in "Malay/Muslim"; the split adds a character the record never prints after the slash, which _get_text_without_split_marks takes out, so the text shows as printed
def _get_split_text(text_column: ColumnElement) -> ColumnElement:
    return func.regexp_replace(
        text_column,
        _SLASH_BETWEEN_WORD_CHARACTERS,
        _SPLIT_SLASH,
        _ALL_MATCHES_REPLACE_FLAG,
    )


def _get_text_without_split_marks(headline: ColumnElement) -> ColumnElement:
    return func.replace(headline, _SPLIT_MARK, _NO_TEXT)


def _get_marked_text(
    text_column: ColumnElement, tsquery: ColumnElement, options: str
) -> ColumnElement:
    return _get_text_without_split_marks(
        func.ts_headline(
            TEXT_SEARCH_CONFIGURATION, _get_split_text(text_column), tsquery, options
        )
    )


def get_headline(query: str, text_column: ColumnElement, options: str) -> ColumnElement:
    return _get_marked_text(
        text_column,
        _get_headline_tsquery(query, get_search_query_groups(query)),
        options,
    )


def _get_any_term_tsquery(terms: tuple[SearchQueryTerm, ...]) -> ColumnElement:
    return reduce(
        lambda left, right: left.op("||")(right),
        [_get_term_tsquery(term) for term in terms],
    )


# NOTE: a report is found by words that can sit in different paragraphs, and ts_headline given every word returns the opening words of a paragraph that lacks one, so such a paragraph is read for any of the words; one that holds them all is read for all of them, as Speech matches reads it, so both lists quote it alike
def get_any_word_headline(
    query: str, tsv_column: ColumnElement, text_column: ColumnElement, options: str
) -> ColumnElement:
    search_query_groups = get_search_query_groups(query)
    headline_tsquery = _get_headline_tsquery(query, search_query_groups)
    unquoted_terms = get_unquoted_terms(search_query_groups)
    if unquoted_terms == ():
        return _get_marked_text(text_column, headline_tsquery, options)
    return _get_marked_text(
        text_column,
        case(
            (func.ts_match_vq(tsv_column, headline_tsquery), headline_tsquery),
            else_=_get_any_term_tsquery(unquoted_terms),
        ),
        options,
    )


def get_all_matches_marked_text(
    text_column: ColumnElement, tsquery: ColumnElement
) -> ColumnElement:
    return _get_marked_text(text_column, tsquery, HIGHLIGHT_ALL_OPTIONS)


# NOTE: a wildcard word marks what its prefilter matches, so a stem prefix wider than the root over-marks (employe! marks employer); the report page is exact, because its words come from the text check
def get_unquoted_words_marked_text(
    query: str, text_column: ColumnElement
) -> ColumnElement:
    marked_terms = get_headline_marked_terms(get_search_query_groups(query))
    if marked_terms == ():
        return text_column
    return get_all_matches_marked_text(text_column, _get_any_term_tsquery(marked_terms))


def _get_marked_term_match(
    term: SearchQueryTerm, text_column: ColumnElement
) -> ColumnElement:
    if term.is_quoted:
        return _get_exact_form_match(term, text_column)
    return text_column.regexp_match(
        get_marking_pattern(term), flags=CASE_INSENSITIVE_FLAG
    )


def get_any_marked_term_filter(
    terms: tuple[SearchQueryTerm, ...], text_column: ColumnElement
) -> ColumnElement:
    return or_(false(), *[_get_marked_term_match(term, text_column) for term in terms])


def get_report_search_unit_tsquery(unit: ReportSearchUnit) -> ColumnElement:
    return reduce(
        lambda left, right: left.op("&&")(right),
        [
            *[_get_term_tsquery(term) for term in unit.terms],
            *[_get_proximity_tsquery(proximity) for proximity in unit.proximities],
        ],
    )


def _get_plain_term_tsquery(term: SearchQueryTerm) -> ColumnElement:
    if term.added_terms != ():
        return reduce(
            lambda left, right: left.op("||")(right),
            [_get_plain_term_tsquery(form) for form in get_term_forms(term)],
        )
    if term.is_wildcard:
        return _get_wildcard_prefilter_tsquery(term)
    words = term.words if term.split_words == () else term.split_words
    return func.plainto_tsquery(TEXT_SEARCH_CONFIGURATION, _WORD_SEPARATOR.join(words))


# NOTE: the unit's words without their positions, which the report vector loses past 16,383; a hyphenated word asks only for its parts, because the record may print them apart
def get_report_search_unit_plain_tsquery(unit: ReportSearchUnit) -> ColumnElement:
    return reduce(
        lambda left, right: left.op("&&")(right),
        [_get_plain_term_tsquery(term) for term in unit.terms],
    )


def get_report_search_unit_text_filters(
    unit: ReportSearchUnit, text_column: ColumnElement
) -> list[ColumnElement]:
    return [
        *[
            _get_exact_form_match(term, text_column)
            for term in unit.terms
            if term.is_quoted
        ],
        *[
            _get_wildcard_text_check(term, text_column)
            for term in unit.terms
            if term.is_wildcard
        ],
    ]


def get_report_search_unit_held_words_filters(
    unit: ReportSearchUnit, tsv_column: ColumnElement, text_column: ColumnElement
) -> list[ColumnElement]:
    return _get_held_words_filters(unit.terms, tsv_column, text_column)


def _get_report_search_unit_index_filters(
    unit: ReportSearchUnit, tsv_column: ColumnElement
) -> list[ColumnElement]:
    unit_tsquery = get_report_search_unit_tsquery(unit)
    if not is_wildcard_word_in_units((unit,)) or unit.proximities == ():
        return [get_report_search_match(tsv_column, unit_tsquery, (unit,))]
    # NOTE: as in get_match_filter, a wildcard beside a distance asks the index for each word once
    words_unit = replace(unit, proximities=())
    return [
        get_report_search_match(
            tsv_column, get_report_search_unit_tsquery(words_unit), (unit,)
        ),
        func.ts_match_vq(tsv_column, unit_tsquery),
    ]


def get_report_search_unit_paragraph_filters(
    unit: ReportSearchUnit, tsv_column: ColumnElement, text_column: ColumnElement
) -> list[ColumnElement]:
    return [
        *_get_report_search_unit_index_filters(unit, tsv_column),
        *get_report_search_unit_text_filters(unit, text_column),
        *get_report_search_unit_held_words_filters(unit, tsv_column, text_column),
    ]


def get_report_search_match(
    tsv_column: ColumnElement,
    tsquery: ColumnElement,
    units: tuple[ReportSearchUnit, ...],
) -> ColumnElement:
    return tsv_column.op(_get_match_operator(is_wildcard_word_in_units(units)))(tsquery)


def get_report_search_any_unit_tsquery(
    units: tuple[ReportSearchUnit, ...],
) -> ColumnElement:
    return reduce(
        lambda left, right: left.op("||")(right),
        [get_report_search_unit_plain_tsquery(unit) for unit in units],
    )


def _get_quoted_lexeme(lexeme: str) -> str:
    escaped_lexeme = lexeme.replace("\\", "\\\\").replace("'", "''")
    return f"'{escaped_lexeme}'"


def get_report_search_any_word_tsquery(
    units: tuple[ReportSearchUnit, ...],
) -> ColumnElement:
    lexemes = sorted({lexeme for unit in units for lexeme in unit.lexemes})
    any_lexeme_tsquery = cast(
        _TSQUERY_OR.join(_get_quoted_lexeme(lexeme) for lexeme in lexemes), TSQUERY
    )
    # NOTE: a wildcard's prefix and a hyphenated word's parts can be words the lexemes lack; any other unit holds only its lexemes and is left out, because Postgres takes a word named twice for twice the paragraphs and picks a slower index
    unlisted_tsqueries = [
        get_report_search_unit_plain_tsquery(form_unit)
        for unit in units
        for form_unit in get_form_units(unit)
        if any(term.is_wildcard or term.split_words != () for term in form_unit.terms)
    ]
    return reduce(
        lambda left, right: left.op("||")(right),
        [any_lexeme_tsquery, *unlisted_tsqueries],
    )
