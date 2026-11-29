import re
from dataclasses import dataclass, field
from itertools import product
from math import prod
from typing import Optional

_QUOTE = '"'
_CURLY_QUOTES = re.compile(r"[“”]")
_OR_OPERATOR = "OR"
_NOT_OPERATOR = "NOT"
_AND_OPERATOR = "AND"
_BUT_OPERATOR = "BUT"
_NEAR_OPERATOR = "NEAR"
# NOTE: AND and BUT change nothing, because every word must appear anyway; they are operators so that "AND NOT x" and "BUT NOT x" leave x out
_OPERATOR_WORDS = frozenset(
    (_OR_OPERATOR, _AND_OPERATOR, _NOT_OPERATOR, _BUT_OPERATOR, _NEAR_OPERATOR)
)
_EXCLUDING_SYMBOL = "%"
_MAX_CHECKED_DISTANCE_WORD_COUNT = 25
_NEAR_WORD_COUNT = 10
_SENTENCE_WORD_COUNT = 25
_SAME_PARAGRAPH_SCOPE = "p"
_SENTENCE_SCOPE = "s"
# NOTE: the Westlaw, Lexis and LawNet connectors; a slash or a plus with a scope never occurs in an English word, so these read in any case, while plain NEAR follows the capitals rule of the other operator words
_CONNECTOR = re.compile(
    r"(?:(?:w|near)?/|(pre|onear)/|(\+))(\d+|[ps])|&", re.IGNORECASE
)
# NOTE: websearch_to_tsquery reads "or" in any case as its OR operator, so where the query means it as a word it is dropped; it is a stop word, so it would match nothing anyway
_OR_WORD = "or"
_OPENING_BRACKET = "("
_CLOSING_BRACKET = ")"
_MIN_TITLE_WORD_LETTER_COUNT = 7
_EXCLUDED_PREFIX = "-"
_HYPHEN = "-"
_WEBSEARCH_OR = " OR "
_WORD_SEPARATOR = " "
_TOKEN = re.compile(r'(-?)"([^"]*)"?|[^\s"]+')
_HYPHEN_BETWEEN_LETTERS = re.compile(r"(?<=[^\W\d_])-(?=[^\W\d_])")
_WORD_EDGE = re.compile(r"^[\W_]+|[\W_]+$")
# NOTE: a quoted word is the whole word, so a hyphen joined to a letter is not a word edge; "employment" does not match "Re-employment"
_EXACT_FORM_START = "(?<![[:alnum:]])(?<![[:alnum:]]-)"
_EXACT_FORM_END = "(?![[:alnum:]])(?!-[[:alnum:]])"
_EXACT_FORM_WORD_SEPARATOR = "[^[:alnum:]]+"
# NOTE: Postgres's english stop words (tsearch_data/english.stop); a hyphenated word with one of these as a part is not split, because the part would vanish from the query ("well-being" would become "well") or the query would match nothing ("to-do")
_STOP_WORDS = frozenset(
    "i me my myself we our ours ourselves you your yours yourself yourselves "
    "he him his himself she her hers herself it its itself they them their "
    "theirs themselves what which who whom this that these those am is are "
    "was were be been being have has had having do does did doing a an the "
    "and but if or because as until while of at by for with about against "
    "between into through during before after above below to from up down in "
    "out on off over under again further then once here there when where why "
    "how all any both each few more most other some such no nor not only own "
    "same so than too very s t can will just don should now".split()
)
_APOSTROPHES = re.compile("['’]")
_EXACT_FORM_APOSTROPHE = "['’]"
MIN_WILDCARD_ROOT_LETTER_COUNT = 3
_TRUNCATION_MARK = "!"
_ANY_LETTERS_MARK = "*"
_ONE_LETTER_MARK = "?"
_WILDCARD_MARK = re.compile(r"[!*?]")
_TRAILING_WILDCARD_MARKS = re.compile(r"[!*]+")
_LEADING_WORD_EDGE = re.compile(r"^[\W_]+")
# NOTE: a trailing ? is a question mark, because readers type questions, so it is punctuation like a comma; ! and * stay, because they are marks at the end of a word too
_PUNCTUATION_AFTER_WORD = re.compile(r"(?:[^\w!*]|_)+$")
_WILDCARD_WORD = re.compile(r"([^\W_]+)([!*?](?:[^\W_]|[-'’!*?])*)")
# NOTE: a wildcard word starts after and ends before any character that is not a letter or digit, so employ! matches re-employment and organi?ation matches organisation-wide, as Lexis does, which ignores hyphens; a quoted word keeps the exact-form start and end, where a hyphenated compound is one word
_WILDCARD_WORD_START = "(?<![[:alnum:]])"
_WILDCARD_WORD_END = "(?![[:alnum:]])"
_WILDCARD_ANY_LETTERS = "[[:alnum:]]*"
_WILDCARD_ONE_LETTER = "[[:alpha:]]"
_EXACT_WORD_MARK = re.compile(r'(?<![^\s(-])#([^\s"()]+)')
_PROVISION_CITATION = re.compile(
    r'(?<![^\s"(])(ss?|art|cl)\.?\s+(\d{1,3}[^\W\d_]{0,3})(?![^\W_])',
    re.IGNORECASE,
)
_PLURAL_SECTION_ABBREVIATION = "ss"
_ARTICLE_ABBREVIATION = "art"
_CLAUSE_ABBREVIATION = "cl"
_SECTION_WORD = "section"
_PLURAL_SECTION_WORD = "sections"
_ARTICLE_WORD = "article"
_CLAUSE_WORD = "clause"


@dataclass(frozen=True)
class SearchQueryTerm:
    words: tuple[str, ...]
    is_quoted: bool
    is_excluded: bool
    split_words: tuple[str, ...] = ()
    is_wildcard: bool = False


@dataclass(frozen=True)
class SearchQueryGroup:
    terms: tuple[SearchQueryTerm, ...]


@dataclass(frozen=True)
class _Connector:
    distance: Optional[int]
    is_ordered: bool
    is_negated: bool


def _get_connector(token: str, is_negated: bool) -> Optional[_Connector]:
    connector = _CONNECTOR.fullmatch(token)
    if connector is None:
        return None
    scope = connector.group(3)
    if scope is None or scope.lower() == _SAME_PARAGRAPH_SCOPE:
        return _Connector(distance=None, is_ordered=False, is_negated=is_negated)
    word_count = (
        _SENTENCE_WORD_COUNT if scope.lower() == _SENTENCE_SCOPE else int(scope)
    )
    if word_count > _MAX_CHECKED_DISTANCE_WORD_COUNT:
        return _Connector(distance=None, is_ordered=False, is_negated=is_negated)
    return _Connector(
        distance=word_count + 1,
        is_ordered=connector.group(1) is not None or connector.group(2) is not None,
        is_negated=is_negated,
    )


@dataclass(frozen=True)
class _Bracket:
    clauses: tuple[tuple[SearchQueryTerm, ...], ...]
    is_excluded: bool
    separators: tuple[Optional[_Connector], ...]
    negated_chain_start_indexes: tuple[int, ...]


def _is_excluded_word_clause(clause: list[SearchQueryTerm | _Bracket]) -> bool:
    return (
        len(clause) == 1
        and isinstance(clause[0], SearchQueryTerm)
        and clause[0].is_excluded
    )


def _is_exclusion_in_operand(operand: SearchQueryTerm | _Bracket) -> bool:
    if isinstance(operand, SearchQueryTerm):
        return operand.is_excluded
    return (
        operand.is_excluded
        or any(term.is_excluded for clause in operand.clauses for term in clause)
        or any(
            connector is not None and connector.is_negated
            for connector in operand.separators
        )
        or operand.negated_chain_start_indexes != ()
    )


@dataclass
class _ClauseList[OperandT: SearchQueryTerm | _Bracket]:
    clauses: list[list[OperandT]] = field(default_factory=list)
    is_or_pending: bool = False
    separators: list[Optional[_Connector]] = field(default_factory=list)
    negated_chain_start_indexes: list[int] = field(default_factory=list)
    pending_connector: Optional[_Connector] = None
    is_connector_without_operand: bool = False
    is_negated_chain_open: bool = False

    def add_operand(self, operand: OperandT) -> None:
        # NOTE: a negation inside a left-out unit has no reading in the brief, so it counts as no operand
        if (
            self.is_negated_chain_open
            and (self.pending_connector is not None or self.is_or_pending)
            and _is_exclusion_in_operand(operand)
        ):
            self.is_connector_without_operand = True
        if self.is_or_pending and self.clauses != []:
            self.clauses[-1].append(operand)
            self.is_or_pending = False
            return
        if self.pending_connector is not None and operand.is_excluded:
            self.is_connector_without_operand = True
        if self.clauses != []:
            self.separators.append(self.pending_connector)
        self.is_negated_chain_open = (
            self.is_negated_chain_open and self.pending_connector is not None
        )
        self.clauses.append([operand])
        self.is_or_pending = False
        self.pending_connector = None

    def _is_negated_chain_start(self, connector: _Connector) -> bool:
        return (
            not connector.is_negated
            and self.pending_connector is None
            and not self.is_or_pending
            and self.clauses != []
            and _is_excluded_word_clause(self.clauses[-1])
            and (self.separators == [] or self.separators[-1] is None)
        )

    # NOTE: an excluded word before any connector, same paragraph included, leaves out the whole unit up to the next space (brief decision 8); an excluded bracket or OR before a connector has no reading in the brief, so it counts as no operand
    def _is_connector_without_operand(self, connector: _Connector) -> bool:
        if (
            self.clauses == []
            or self.pending_connector is not None
            or self.is_or_pending
        ):
            return True
        if connector.is_negated and self.is_negated_chain_open:
            return True
        if not any(operand.is_excluded for operand in self.clauses[-1]):
            return False
        return not self._is_negated_chain_start(connector)

    def add_connector(self, connector: _Connector) -> None:
        if self._is_connector_without_operand(connector):
            self.is_connector_without_operand = True
        if self._is_negated_chain_start(connector):
            self.negated_chain_start_indexes.append(len(self.clauses) - 1)
            self.is_negated_chain_open = True
        self.pending_connector = connector

    def close(self) -> None:
        if self.pending_connector is not None:
            self.is_connector_without_operand = True


def _get_words(text: str) -> tuple[str, ...]:
    return tuple(
        trimmed_word
        for trimmed_word in (_WORD_EDGE.sub("", word) for word in text.split())
        if trimmed_word != ""
    )


def _get_split_words(word: str) -> tuple[str, ...]:
    parts = _HYPHEN_BETWEEN_LETTERS.split(word)
    if len(parts) == 1 or any(part.lower() in _STOP_WORDS for part in parts):
        return ()
    return tuple(parts)


def _get_term(
    words: tuple[str, ...], is_quoted: bool, is_excluded: bool, is_wildcard: bool
) -> SearchQueryTerm:
    return SearchQueryTerm(
        words=words,
        is_quoted=is_quoted,
        is_excluded=is_excluded,
        # NOTE: a hyphen typed between letters also finds the words written apart, because the record may print "Kian Min" where the query says "Kian-Min"; Postgres reads an unsplit hyphenated word such as "well-being" itself, and an excluded word keeps only its hyphen, because a term excluded in two words would exclude only the first
        split_words=(
            ()
            if is_quoted or is_excluded or is_wildcard
            else _get_split_words(words[0])
        ),
        is_wildcard=is_wildcard,
    )


def _get_wildcard_word_match(bare_token: str) -> Optional[re.Match[str]]:
    return _WILDCARD_WORD.fullmatch(
        _PUNCTUATION_AFTER_WORD.sub("", _LEADING_WORD_EDGE.sub("", bare_token))
    )


def _is_group_searchable(terms: tuple[SearchQueryTerm, ...]) -> bool:
    return any(not term.is_excluded for term in terms)


def _get_provision_word(abbreviation: str) -> str:
    lowercase_abbreviation = abbreviation.lower()
    if lowercase_abbreviation == _PLURAL_SECTION_ABBREVIATION:
        return _PLURAL_SECTION_WORD
    if lowercase_abbreviation == _ARTICLE_ABBREVIATION:
        return _ARTICLE_WORD
    if lowercase_abbreviation == _CLAUSE_ABBREVIATION:
        return _CLAUSE_WORD
    return _SECTION_WORD


def _is_inside_quotes(text: str, position: int) -> bool:
    return text.count(_QUOTE, 0, position) % 2 == 1


def _get_spelled_out_provision_citation(citation: re.Match[str]) -> str:
    spelled_out_citation = (
        _get_provision_word(citation.group(1)) + _WORD_SEPARATOR + citation.group(2)
    )
    # NOTE: Hansard prints "section 33B" where a lawyer writes "s 33B", and "s" is a stop word, so the citation is spelled out; outside quotes it becomes a phrase of its own, or it would match 33B anywhere in the paragraph
    if _is_inside_quotes(citation.string, citation.start()):
        return spelled_out_citation
    return _QUOTE + spelled_out_citation + _QUOTE


def _get_exact_word(exact_word_mark: re.Match[str]) -> str:
    # NOTE: Westlaw's # asks for the exact form, which is what quotes mean here; inside quotes it is already exact, so it is left as typed
    if _is_inside_quotes(exact_word_mark.string, exact_word_mark.start()):
        return exact_word_mark.group(0)
    return _QUOTE + exact_word_mark.group(1) + _QUOTE


def _get_query_to_parse(query: str) -> str:
    return _PROVISION_CITATION.sub(
        _get_spelled_out_provision_citation,
        _EXACT_WORD_MARK.sub(_get_exact_word, _CURLY_QUOTES.sub(_QUOTE, query)),
    )


# NOTE: report titles before 2011 are printed in capitals and get pasted whole, as in "SINGAPOREANS NOT COVERED BY MEDISHIELD", so a query typed in capitals with a word of seven letters or more reads OR, AND and NOT as words; every such title holding OR or NOT has a word that long (54 on 13 Nov 2026), while an acronym search such as "POFMA OR FICA" has none and keeps its operators
def _is_query_a_title_in_capitals(query: str) -> bool:
    return not any(character.islower() for character in query) and any(
        sum(character.isalpha() for character in word) >= _MIN_TITLE_WORD_LETTER_COUNT
        for word in _get_words(query)
    )


def _is_closing_bracket(token: str) -> bool:
    return token.endswith(_CLOSING_BRACKET) and token.count(
        _OPENING_BRACKET
    ) < token.count(_CLOSING_BRACKET)


def _is_at_word_start(text: str, position: int) -> bool:
    return position == 0 or text[position - 1].isspace()


class _SearchQueryParser:
    def __init__(self, is_operator_word_read: bool):
        self.is_operator_word_read = is_operator_word_read
        self.clause_list = _ClauseList[SearchQueryTerm | _Bracket]()
        self.bracket_clause_list = _ClauseList[SearchQueryTerm]()
        self.is_bracket_open = False
        self.is_bracket_excluded = False
        self.is_exclusion_pending = False
        self.is_short_wildcard_root_read = False
        self.is_connector_without_operand_read = False
        self.is_not_operator_last = False

    def _get_current_clause_list(
        self,
    ) -> _ClauseList[SearchQueryTerm] | _ClauseList[SearchQueryTerm | _Bracket]:
        if self.is_bracket_open:
            return self.bracket_clause_list
        return self.clause_list

    def _add_term(
        self,
        words: tuple[str, ...],
        is_quoted: bool,
        is_excluded: bool,
        is_wildcard: bool,
    ) -> None:
        if words == ():
            return
        self._get_current_clause_list().add_operand(
            _get_term(
                words, is_quoted, is_excluded != self.is_exclusion_pending, is_wildcard
            )
        )
        self.is_exclusion_pending = False
        self.is_not_operator_last = False

    def _open_bracket(self, is_excluded: bool) -> None:
        self.is_bracket_open = True
        self.is_bracket_excluded = is_excluded != self.is_exclusion_pending
        self.is_exclusion_pending = False
        self.is_not_operator_last = False

    def close_bracket(self) -> None:
        self.bracket_clause_list.close()
        self.is_connector_without_operand_read = (
            self.is_connector_without_operand_read
            or self.bracket_clause_list.is_connector_without_operand
        )
        if self.bracket_clause_list.clauses != []:
            self.clause_list.add_operand(
                _Bracket(
                    clauses=tuple(
                        tuple(clause) for clause in self.bracket_clause_list.clauses
                    ),
                    is_excluded=self.is_bracket_excluded,
                    separators=tuple(self.bracket_clause_list.separators),
                    negated_chain_start_indexes=tuple(
                        self.bracket_clause_list.negated_chain_start_indexes
                    ),
                )
            )
        self.bracket_clause_list = _ClauseList[SearchQueryTerm]()
        self.is_bracket_open = False

    def _read_operator_word(self, operator_word: str) -> None:
        if operator_word == _OR_OPERATOR:
            self._get_current_clause_list().is_or_pending = True
        if operator_word == _NOT_OPERATOR:
            self.is_exclusion_pending = not self.is_exclusion_pending
        self.is_not_operator_last = operator_word == _NOT_OPERATOR

    def _read_connector(self, connector: _Connector) -> None:
        self.is_not_operator_last = False
        # NOTE: a negated same-paragraph connector is a plain exclusion of the next word, so NOT /p reads as NOT and never joins two clauses
        if connector.is_negated and connector.distance is None:
            return
        if connector.is_negated:
            self.is_exclusion_pending = False
        self._get_current_clause_list().add_connector(connector)

    def _read_bare_token(self, bare_token: str, is_excluded: bool) -> None:
        if self.is_operator_word_read and bare_token in _OPERATOR_WORDS:
            if not is_excluded:
                if bare_token == _NEAR_OPERATOR:
                    self._read_connector(
                        _Connector(
                            distance=_NEAR_WORD_COUNT + 1,
                            is_ordered=False,
                            is_negated=self.is_not_operator_last
                            and self.is_exclusion_pending,
                        )
                    )
                    return
                self._read_operator_word(bare_token)
            return
        if bare_token == _EXCLUDING_SYMBOL:
            self.is_exclusion_pending = not self.is_exclusion_pending
            self.is_not_operator_last = False
            return
        connector = _get_connector(
            bare_token, self.is_not_operator_last and self.is_exclusion_pending
        )
        if connector is not None:
            self._read_connector(connector)
            return
        wildcard_word = _get_wildcard_word_match(bare_token)
        if (
            wildcard_word is not None
            and len(wildcard_word.group(1)) >= MIN_WILDCARD_ROOT_LETTER_COUNT
        ):
            self._add_term((wildcard_word.group(0),), False, is_excluded, True)
            return
        if (
            wildcard_word is not None
            and _TRAILING_WILDCARD_MARKS.fullmatch(wildcard_word.group(2)) is not None
        ):
            self.is_short_wildcard_root_read = True
        words = _get_words(bare_token)
        if words != () and words[0].lower() == _OR_WORD:
            return
        self._add_term(words, False, is_excluded, False)

    def read_quoted_token(self, quoted_text: str, is_excluded: bool) -> None:
        self._add_term(_get_words(quoted_text), True, is_excluded, False)

    def read_unquoted_token(self, token: str, is_at_word_start: bool) -> None:
        # NOTE: a dash with a space after it, or alone, is punctuation, as in a pasted title such as "HEAD S - MINISTRY"; only a dash attached to the next word excludes it
        is_excluded = token.startswith(_EXCLUDED_PREFIX) and token != _EXCLUDED_PREFIX
        bare_token = token.removeprefix(_EXCLUDED_PREFIX)
        # NOTE: a bracket opens only where a word starts and closes only on a bracket the word itself did not open, so "33B(2)(a)" stays a word; brackets go one level deep, as a nested one is read as part of its word
        if (
            is_at_word_start
            and not self.is_bracket_open
            and bare_token.startswith(_OPENING_BRACKET)
        ):
            self._open_bracket(is_excluded)
            self.read_unquoted_token(
                bare_token.removeprefix(_OPENING_BRACKET), is_at_word_start=False
            )
            return
        if not self.is_bracket_open or not _is_closing_bracket(bare_token):
            self._read_bare_token(bare_token, is_excluded)
            return
        self._read_bare_token(bare_token.removesuffix(_CLOSING_BRACKET), is_excluded)
        self.close_bracket()

    def get_clauses(self) -> tuple[tuple[SearchQueryTerm | _Bracket, ...], ...]:
        return tuple(tuple(clause) for clause in self.clause_list.clauses)


def _get_parsed_search_query(query: str) -> _SearchQueryParser:
    parser = _SearchQueryParser(
        is_operator_word_read=not _is_query_a_title_in_capitals(query)
    )
    query_to_parse = _get_query_to_parse(query)
    for match in _TOKEN.finditer(query_to_parse):
        if match.group(2) is not None:
            parser.read_quoted_token(
                match.group(2), is_excluded=match.group(1) == _EXCLUDED_PREFIX
            )
            continue
        parser.read_unquoted_token(
            match.group(0), _is_at_word_start(query_to_parse, match.start())
        )
    parser.close_bracket()
    parser.clause_list.close()
    parser.is_connector_without_operand_read = (
        parser.is_connector_without_operand_read
        or parser.clause_list.is_connector_without_operand
    )
    return parser


# NOTE: OR binds before AND, as in Westlaw and Lexis, so the query is an AND of clauses that each hold alternatives; "hawker rent OR lease" is hawker with rent or lease
def _get_search_query_clauses(
    query: str,
) -> tuple[tuple[SearchQueryTerm | _Bracket, ...], ...]:
    return _get_parsed_search_query(query).get_clauses()


def _get_negated_term(term: SearchQueryTerm) -> SearchQueryTerm:
    return _get_term(term.words, term.is_quoted, not term.is_excluded, term.is_wildcard)


def _get_operand_groups(
    operand: SearchQueryTerm | _Bracket,
) -> tuple[tuple[SearchQueryTerm, ...], ...]:
    if isinstance(operand, SearchQueryTerm):
        return ((operand,),)
    # NOTE: a bracket is an AND of clauses of alternatives, so leaving it out is an OR of groups that each leave out every alternative of one clause
    if operand.is_excluded:
        return tuple(
            tuple(_get_negated_term(term) for term in clause)
            for clause in operand.clauses
        )
    return tuple(product(*operand.clauses))


def _get_operand_group_count(operand: SearchQueryTerm | _Bracket) -> int:
    if isinstance(operand, SearchQueryTerm):
        return 1
    if operand.is_excluded:
        return len(operand.clauses)
    return prod(len(clause) for clause in operand.clauses)


def _get_operand_terms(
    operand: SearchQueryTerm | _Bracket,
) -> tuple[SearchQueryTerm, ...]:
    if isinstance(operand, SearchQueryTerm):
        return (operand,)
    if operand.is_excluded:
        return tuple(
            _get_negated_term(term) for clause in operand.clauses for term in clause
        )
    return tuple(term for clause in operand.clauses for term in clause)


def _get_all_search_query_groups(query: str) -> tuple[SearchQueryGroup, ...]:
    clause_groups = [
        [group for operand in clause for group in _get_operand_groups(operand)]
        for clause in _get_search_query_clauses(query)
    ]
    return tuple(
        SearchQueryGroup(terms=tuple(term for group in combination for term in group))
        for combination in product(*clause_groups)
    )


def get_search_query_group_count(query: str) -> int:
    return prod(
        sum(_get_operand_group_count(operand) for operand in clause)
        for clause in _get_search_query_clauses(query)
    )


def get_search_query_groups(query: str) -> tuple[SearchQueryGroup, ...]:
    return tuple(
        group
        for group in _get_all_search_query_groups(query)
        if _is_group_searchable(group.terms)
    )


# NOTE: read from the clauses rather than the groups, because it runs before the group count is checked; every term lands in at least one group, so the answer is the same
def is_query_only_excluded_words(query: str) -> bool:
    terms = [
        term
        for clause in _get_search_query_clauses(query)
        for operand in clause
        for term in _get_operand_terms(operand)
    ]
    return terms != [] and all(term.is_excluded for term in terms)


def get_excluded_term_groups(query: str) -> tuple[SearchQueryGroup, ...]:
    return tuple(
        SearchQueryGroup(terms=tuple(term for term in group.terms if term.is_excluded))
        for group in _get_all_search_query_groups(query)
        if any(term.is_excluded for term in group.terms)
    )


def is_quote_in_query(query: str) -> bool:
    return _QUOTE in _get_query_to_parse(query)


# NOTE: the same rule as hasSearchOperatorWord in app/src/lib/searchQuery.ts, so the page text and the app's search page show the same note when nothing matches
def is_operator_word_in_query(query: str) -> bool:
    is_operator_word_read = not _is_query_a_title_in_capitals(query)
    return any(
        word.startswith(_EXCLUDED_PREFIX)
        or word == _EXCLUDING_SYMBOL
        or (is_operator_word_read and (word == _OR_OPERATOR or word == _NOT_OPERATOR))
        for word in query.split()
    )


def is_quoted_or_query(query: str) -> bool:
    return len(get_search_query_groups(query)) > 1 and is_quote_in_query(query)


def is_hyphenated_word_in_query(query: str) -> bool:
    return any(
        _HYPHEN in word
        for group in get_search_query_groups(query)
        for term in group.terms
        if not term.is_excluded
        for word in term.words
    )


def _get_websearch_term(term: SearchQueryTerm) -> str:
    words = _WORD_SEPARATOR.join(term.words)
    if term.is_quoted:
        return _QUOTE + words + _QUOTE
    if term.is_excluded:
        return _EXCLUDED_PREFIX + words
    return words


def get_split_phrase_websearch_query(term: SearchQueryTerm) -> str:
    return _QUOTE + _WORD_SEPARATOR.join(term.split_words) + _QUOTE


def get_group_websearch_query(terms: tuple[SearchQueryTerm, ...]) -> str:
    return _WORD_SEPARATOR.join(
        _get_websearch_term(term)
        for term in terms
        if not term.is_quoted or not term.is_excluded
    )


def _get_unquoted_websearch_term(term: SearchQueryTerm) -> str:
    if term.is_excluded:
        return _EXCLUDED_PREFIX + _WORD_SEPARATOR.join(term.words)
    if term.is_quoted:
        return _WORD_SEPARATOR.join(_QUOTE + word + _QUOTE for word in term.words)
    return _WORD_SEPARATOR.join(term.words)


def get_unquoted_websearch_query(groups: tuple[SearchQueryGroup, ...]) -> str:
    return _WEBSEARCH_OR.join(
        _WORD_SEPARATOR.join(
            _get_unquoted_websearch_term(term)
            for term in group.terms
            if not term.is_quoted or not term.is_excluded
        )
        for group in groups
    )


def get_websearch_query(groups: tuple[SearchQueryGroup, ...]) -> str:
    return _WEBSEARCH_OR.join(
        get_group_websearch_query(group.terms) for group in groups
    )


def get_exact_form_pattern(words: tuple[str, ...]) -> str:
    return (
        _EXACT_FORM_START
        + _EXACT_FORM_WORD_SEPARATOR.join(
            _APOSTROPHES.sub(_EXACT_FORM_APOSTROPHE, re.escape(word)) for word in words
        )
        + _EXACT_FORM_END
    )


def get_wildcard_root(term: SearchQueryTerm) -> str:
    return _WILDCARD_MARK.split(term.words[0], maxsplit=1)[0]


def get_wildcard_leading_parts(term: SearchQueryTerm) -> tuple[str, ...]:
    root = get_wildcard_root(term)
    return tuple(
        root[:letter_count]
        for letter_count in range(MIN_WILDCARD_ROOT_LETTER_COUNT, len(root))
    )


def _get_wildcard_pattern_part(character: str) -> str:
    if character == _ONE_LETTER_MARK:
        return _WILDCARD_ONE_LETTER
    if character == _TRUNCATION_MARK or character == _ANY_LETTERS_MARK:
        return _WILDCARD_ANY_LETTERS
    return _APOSTROPHES.sub(_EXACT_FORM_APOSTROPHE, re.escape(character))


def get_wildcard_pattern(term: SearchQueryTerm) -> str:
    word = term.words[0]
    pattern = _WILDCARD_WORD_START + "".join(
        _get_wildcard_pattern_part(character) for character in word
    )
    # NOTE: a word that ends in a mark needs no end, because the mark already takes every letter after the root
    if _WILDCARD_MARK.fullmatch(word[-1]) is not None:
        return pattern
    return pattern + _WILDCARD_WORD_END


def get_quoted_websearch_query(groups: tuple[SearchQueryGroup, ...]) -> str:
    # NOTE: a bracket repeats each term outside it in every group, so each term is listed once
    return _WEBSEARCH_OR.join(
        dict.fromkeys(
            _get_websearch_term(term)
            for group in groups
            for term in group.terms
            if term.is_quoted and not term.is_excluded
        )
    )


def _get_words_to_mark(term: SearchQueryTerm) -> tuple[str, ...]:
    content_words = tuple(
        word for word in term.words if word.lower() not in _STOP_WORDS
    )
    # NOTE: Postgres marks every word of a quoted phrase wherever it appears, so a stop word in the phrase would mark each "of" in the text; a phrase of stop words alone keeps them, or nothing would be marked
    if content_words == () and term.is_quoted:
        return term.words
    return content_words


def get_words_to_mark_websearch_query(groups: tuple[SearchQueryGroup, ...]) -> str:
    return _WEBSEARCH_OR.join(
        dict.fromkeys(
            _QUOTE + word + _QUOTE
            for group in groups
            for term in group.terms
            if not term.is_excluded
            for word in _get_words_to_mark(term)
        )
    )


def get_stemmed_websearch_query(groups: tuple[SearchQueryGroup, ...]) -> str:
    return _WEBSEARCH_OR.join(
        dict.fromkeys(
            _get_websearch_term(term)
            for group in groups
            for term in group.terms
            if not term.is_quoted and not term.is_excluded
        )
    )


def get_quoted_words_to_mark(groups: tuple[SearchQueryGroup, ...]) -> list[str]:
    return [
        word.lower()
        for group in groups
        for term in group.terms
        if term.is_quoted and not term.is_excluded
        for word in _get_words_to_mark(term)
    ]
