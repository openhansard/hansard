import re
from dataclasses import dataclass, field, replace
from functools import reduce
from itertools import product
from math import prod
from typing import Optional

from utils.spelling_names import SPELLING_NAMES
from utils.spelling_variants import SPELLING_VARIANTS, SpellingVariant

_QUOTE = '"'
_CURLY_QUOTES = re.compile(r"[“”]")
_OR_OPERATOR = "OR"
_NOT_OPERATOR = "NOT"
_AND_OPERATOR = "AND"
_BUT_OPERATOR = "BUT"
_NEAR_OPERATOR = "NEAR"
# NOTE: AND and BUT change nothing in paragraph search, because every word must appear anyway; they are operators so that "AND NOT x" and "BUT NOT x" leave x out, and a typed AND marks the words on both sides required, which only report search reads
_OPERATOR_WORDS = frozenset(
    (_OR_OPERATOR, _AND_OPERATOR, _NOT_OPERATOR, _BUT_OPERATOR, _NEAR_OPERATOR)
)
_EXCLUDING_SYMBOL = "%"
_MAX_CHECKED_DISTANCE_WORD_COUNT = 25
_MAX_SPELLED_GROUP_COUNT = 4
_MAX_PHRASE_OR_CHECKED_SPELLING_COUNT = 4
_NEAR_WORD_COUNT = 10
_SENTENCE_WORD_COUNT = 25
_SAME_PARAGRAPH_SCOPE = "p"
_SENTENCE_SCOPE = "s"
_ORDERED_DIRECTION_COUNT = 1
_EITHER_ORDER_DIRECTION_COUNT = 2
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
_NO_CITATIONS: frozenset[str] = frozenset()
_TOKEN = re.compile(r'(-?)"([^"]*)"?|[^\s"]+')
_HYPHEN_BETWEEN_LETTERS = re.compile(r"(?<=[^\W\d_])-(?=[^\W\d_])")
_WORD_EDGE = re.compile(r"^[\W_]+|[\W_]+$")
_NON_WORD_CHARACTERS = re.compile(r"[\W_]+")
_PUNCTUATION_INSIDE_WORD = re.compile(r"[^\W_][\W_]+[^\W_]")
# NOTE: a quoted word is the whole word, so a hyphen joined to a letter is not a word edge; "employment" does not match "Re-employment"
_EXACT_FORM_START = "(?<![[:alnum:]])(?<![[:alnum:]]-)"
_EXACT_FORM_END = "(?![[:alnum:]])(?!-[[:alnum:]])"
_EXACT_FORM_WORD_SEPARATOR = "[^[:alnum:]]+"
_POSTGRES_WORD_CHARACTER = "[[:alnum:]]"
_POSTGRES_NON_WORD_CHARACTER = "[^[:alnum:]]"
# NOTE: Python counts a superscript, a subscript or a fraction as a digit and Postgres does not, so without this "POFMA" beside a footnote's ² would be found and left unmarked
_PYTHON_WORD_CHARACTER = r"[^\W_²³¹⁰⁴-⁹₀-₉¼-¾⅐-⅟]"
_PYTHON_NON_WORD_CHARACTER = r"[\W_²³¹⁰⁴-⁹₀-₉¼-¾⅐-⅟]"
_MIN_CAPITALS_TERM_LETTER_COUNT = 2
_MAX_CAPITALS_TERM_LETTER_COUNT = 5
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
_QUERY_WORD = re.compile(r"[\w!*?]+(?:-[\w!*?]+)*")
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
_PYTHON_LETTER_CHARACTER = r"[^\W\d_]"
_PATTERN_ALTERNATIVE = "|"
_NON_CAPTURING_GROUP_START = "(?:"
_GROUP_END = ")"
_EXACT_WORD_MARK = re.compile(r'(?<![^\s(-])#([^\s"()]+)')
# NOTE: a name that opens with A*, such as A*STAR, which without quotes would search for "star"; other short roots keep their reading, because co*op finds co-op, and a slash-joined name is left out, because the scraper's search vectors split it
_A_STAR_NAME = re.compile(
    r'(?<![^\s(-])((?:[^\w\s"()#/-]|_)*[aA]\*[^\W\d_][^\s"()/]*?)(?:[\'\u2019]s)?(?=[\s"()]|$)'
)
_SLASH = "/"
# NOTE: a slash-joined word runs from a space, bracket or quote to the next, marks included, because the scraper's search vectors also split the slash in "$94/MWh" and "_Malay/Muslim"; it never starts after a letter, digit, slash or wildcard mark, never holds a wildcard mark and leaves a leading dash outside, so a wildcard word and an exclusion keep their reading
_SLASH_JOINED_WORD = re.compile(
    r'(?<![^\W_]|[/!*?])(?!-)(?:[^\s"()!*?]|\?(?![^\W_]))*/(?:[^\s"()!*?]|\?(?![^\W_]))*(?=[\s"()]|$)'
)
_SLASH_JOINED_RUN = re.compile(r"[^\W_]+(?:/[^\W_]+)+")
_LETTER = re.compile(r"[^\W\d_]")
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
_TSQUERY_LEXEME = re.compile(r"'((?:[^']|'')*)'")
_TSQUERY_ESCAPE = re.compile(r"''|\\\\")
_TSQUERY_PHRASE_OPERATOR = "<"


@dataclass(frozen=True)
class SearchQueryTerm:
    words: tuple[str, ...]
    is_quoted: bool
    is_excluded: bool
    split_words: tuple[str, ...] = ()
    is_wildcard: bool = False
    is_required: bool = False
    is_phrase: bool = False
    held_words_pattern: str = ""
    added_terms: tuple["SearchQueryTerm", ...] = ()


@dataclass(frozen=True)
class SearchQueryProximity:
    left_terms: tuple[SearchQueryTerm, ...]
    right_terms: tuple[SearchQueryTerm, ...]
    distance: int
    is_ordered: bool
    is_negated: bool


@dataclass(frozen=True)
class SearchQueryExcludedUnit:
    terms: tuple[SearchQueryTerm, ...]
    proximities: tuple[SearchQueryProximity, ...]


@dataclass(frozen=True)
class SearchQueryGroup:
    terms: tuple[SearchQueryTerm, ...]
    proximities: tuple[SearchQueryProximity, ...] = ()
    excluded_units: tuple[SearchQueryExcludedUnit, ...] = ()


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
    and_left_clause_index: Optional[int] = None
    required_clause_indexes: list[int] = field(default_factory=list)

    def _require_and_operands(self, operand: OperandT) -> None:
        if self.and_left_clause_index is not None and not operand.is_excluded:
            self.required_clause_indexes.extend(
                (self.and_left_clause_index, len(self.clauses))
            )
        self.and_left_clause_index = None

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
            self.and_left_clause_index = None
            return
        if self.pending_connector is not None and operand.is_excluded:
            self.is_connector_without_operand = True
        if self.clauses != []:
            self.separators.append(self.pending_connector)
        self._require_and_operands(operand)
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

    # NOTE: an AND before an excluded word, a connector or an OR is part of "AND NOT x" or has no reading, so it marks nothing
    def add_and_operator(self) -> None:
        if (
            self.clauses == []
            or self.pending_connector is not None
            or self.is_or_pending
        ):
            return
        self.and_left_clause_index = len(self.clauses) - 1

    def add_connector(self, connector: _Connector) -> None:
        self.and_left_clause_index = None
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


def _get_added_term(spelling_variant: SpellingVariant) -> SearchQueryTerm:
    words = tuple(spelling_variant.added_word.split())
    return replace(
        _get_term(words, False, False, False),
        is_phrase=len(words) > 1,
        held_words_pattern=spelling_variant.held_words_pattern,
    )


def _get_python_wildcard_pattern(term: SearchQueryTerm) -> re.Pattern[str]:
    return re.compile(
        get_wildcard_pattern(term)
        .replace(_POSTGRES_WORD_CHARACTER, _PYTHON_WORD_CHARACTER)
        .replace(_WILDCARD_ONE_LETTER, _PYTHON_LETTER_CHARACTER),
        re.IGNORECASE,
    )


def _get_other_spelling(typed_word: str) -> str:
    return next(
        spelling_name.other_spelling
        for spelling_name in SPELLING_NAMES
        if spelling_name.typed_word == typed_word
    )


# NOTE: the query is read as written, so a word counts whether it is typed, quoted or left out
def _is_word_in_query(word: str, query: str) -> bool:
    query_words = _QUERY_WORD.findall(query.lower())
    unmarked_words = _WORD_SEPARATOR.join(
        _WILDCARD_MARK.sub("", query_word) for query_word in query_words
    )
    if f" {word} " in f" {unmarked_words} ":
        return True
    return any(
        _get_python_wildcard_pattern(
            _get_term((query_word,), False, False, True)
        ).fullmatch(word)
        is not None
        for query_word in query_words
        if _WILDCARD_MARK.search(query_word) is not None
    )


def _is_other_spelling_in_query(
    spelling_variants: tuple[SpellingVariant, ...], query: str
) -> bool:
    other_spellings = dict.fromkeys(
        other_spelling
        for spelling_variant in spelling_variants
        for other_spelling in (
            spelling_variant.added_word,
            *[
                _get_other_spelling(typed_word)
                for typed_word in spelling_variant.typed_words.split()
            ],
        )
    )
    return any(
        _is_word_in_query(other_spelling, query) for other_spelling in other_spellings
    )


# NOTE: a quoted word, a wildcard word and a left-out word stay as typed, and so does a word whose other spelling the search already holds, typed or left out
def _get_term_with_added_terms(term: SearchQueryTerm, query: str) -> SearchQueryTerm:
    if term.is_quoted or term.is_excluded or term.is_wildcard:
        return term
    spelling_variants = tuple(
        spelling_variant
        for spelling_variant in SPELLING_VARIANTS
        if term.words[0].lower() in spelling_variant.typed_words.split()
    )
    if _is_other_spelling_in_query(spelling_variants, query):
        return term
    return replace(
        term,
        added_terms=tuple(
            _get_added_term(spelling_variant) for spelling_variant in spelling_variants
        ),
    )


# NOTE: the word as typed, then each other spelling read with it
def get_term_forms(term: SearchQueryTerm) -> tuple[SearchQueryTerm, ...]:
    return (replace(term, added_terms=()), *term.added_terms)


def _get_required_term(term: SearchQueryTerm) -> SearchQueryTerm:
    if term.is_excluded:
        return term
    return replace(term, is_required=True)


def _get_wildcard_word_match(bare_token: str) -> Optional[re.Match[str]]:
    return _WILDCARD_WORD.fullmatch(
        _PUNCTUATION_AFTER_WORD.sub("", _LEADING_WORD_EDGE.sub("", bare_token))
    )


# NOTE: the paragraph index leaves stop words out, so it reads a phrase that holds one by its other words only
def is_stop_word_in_term(term: SearchQueryTerm) -> bool:
    return any(part.lower() in _STOP_WORDS for part in _get_word_parts(term))


def get_indexed_word_count(term: SearchQueryTerm) -> int:
    return sum(part.lower() not in _STOP_WORDS for part in _get_word_parts(term))


def _get_word_parts(term: SearchQueryTerm) -> list[str]:
    return [
        part
        for word in term.words
        for part in _NON_WORD_CHARACTERS.split(word)
        if part != ""
    ]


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


def _get_spelled_out_citation_words(citation: re.Match[str]) -> str:
    return _get_provision_word(citation.group(1)) + _WORD_SEPARATOR + citation.group(2)


def _get_spelled_out_provision_citation(citation: re.Match[str]) -> str:
    spelled_out_citation = _get_spelled_out_citation_words(citation)
    # NOTE: Hansard prints "section 33B" where a lawyer writes "s 33B", and "s" is a stop word, so the citation is spelled out; outside quotes it becomes a phrase of its own, or it would match 33B anywhere in the paragraph
    if _is_inside_quotes(citation.string, citation.start()):
        return spelled_out_citation
    return _QUOTE + spelled_out_citation + _QUOTE


def _get_exact_word(exact_word_mark: re.Match[str]) -> str:
    # NOTE: Westlaw's # asks for the exact form, which is what quotes mean here; inside quotes it is already exact, so it is left as typed
    if _is_inside_quotes(exact_word_mark.string, exact_word_mark.start()):
        return exact_word_mark.group(0)
    return _QUOTE + exact_word_mark.group(1) + _QUOTE


def _get_exact_a_star_name(a_star_name: re.Match[str]) -> str:
    if _is_inside_quotes(a_star_name.string, a_star_name.start()):
        return a_star_name.group(0)
    return _QUOTE + a_star_name.group(1) + _QUOTE


# NOTE: the scraper's search vectors keep a run of letters and digits joined by slashes whole when it holds no letter, so a typed 1/2 or 24/7 still asks for the joined word and never finds "1, 2 and 3-room flats"
def _get_split_slash_joined_run(slash_joined_run: re.Match[str]) -> str:
    if _LETTER.search(slash_joined_run.group(0)) is None:
        return slash_joined_run.group(0)
    return slash_joined_run.group(0).replace(_SLASH, _WORD_SEPARATOR)


def _get_split_slash_joined_word(slash_joined_word: re.Match[str]) -> str:
    if _CONNECTOR.fullmatch(slash_joined_word.group(0)) is not None:
        return slash_joined_word.group(0)
    split_word = _SLASH_JOINED_RUN.sub(
        _get_split_slash_joined_run, slash_joined_word.group(0)
    )
    if split_word == slash_joined_word.group(0):
        return split_word
    # NOTE: the scraper's search vectors read a slash between letters or digits as a space when the run around it holds a letter, because Postgres reads "Malay/Muslim" as one word that no search for Muslim finds; so the typed word becomes a phrase of its parts, quoted, which keeps the exact words the joined word matched before and also finds them printed apart
    if _is_inside_quotes(slash_joined_word.string, slash_joined_word.start()):
        return split_word
    return _QUOTE + split_word + _QUOTE


def _get_query_with_exact_words_quoted(query: str) -> str:
    return _A_STAR_NAME.sub(
        _get_exact_a_star_name,
        _EXACT_WORD_MARK.sub(_get_exact_word, _CURLY_QUOTES.sub(_QUOTE, query)),
    )


def _get_query_to_parse(query: str) -> str:
    return _SLASH_JOINED_WORD.sub(
        _get_split_slash_joined_word,
        _PROVISION_CITATION.sub(
            _get_spelled_out_provision_citation,
            _get_query_with_exact_words_quoted(query),
        ),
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

    def _close_bracket(self) -> None:
        self.bracket_clause_list.close()
        self.is_connector_without_operand_read = (
            self.is_connector_without_operand_read
            or self.bracket_clause_list.is_connector_without_operand
        )
        if self.bracket_clause_list.clauses != []:
            self.clause_list.add_operand(
                _Bracket(
                    clauses=tuple(
                        tuple(_get_required_term(term) for term in clause)
                        if clause_index
                        in self.bracket_clause_list.required_clause_indexes
                        else tuple(clause)
                        for clause_index, clause in enumerate(
                            self.bracket_clause_list.clauses
                        )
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
        if operator_word == _AND_OPERATOR:
            self._get_current_clause_list().add_and_operator()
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
        self._close_bracket()

    def close(self) -> None:
        self._close_bracket()
        self.clause_list.close()
        self.is_connector_without_operand_read = (
            self.is_connector_without_operand_read
            or self.clause_list.is_connector_without_operand
        )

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
    parser.close()
    return parser


# NOTE: OR binds before AND, as in Westlaw and Lexis, so the query is an AND of clauses that each hold alternatives; "hawker rent OR lease" is hawker with rent or lease
def _get_search_query_clauses(
    query: str,
) -> tuple[tuple[SearchQueryTerm | _Bracket, ...], ...]:
    return _get_parsed_search_query(query).get_clauses()


def _get_negated_term(term: SearchQueryTerm) -> SearchQueryTerm:
    return _get_term(term.words, term.is_quoted, not term.is_excluded, term.is_wildcard)


@dataclass(frozen=True)
class _OperandAlternative:
    terms: tuple[SearchQueryTerm, ...]
    proximities: tuple[SearchQueryProximity, ...]
    excluded_units: tuple[SearchQueryExcludedUnit, ...]


@dataclass(frozen=True)
class _ConnectorResolution:
    unit_indexes: tuple[frozenset[int], ...]
    proximities: tuple[SearchQueryProximity, ...]
    negated_operand_indexes: frozenset[int]


def _get_proximity_sides(
    unit: frozenset[int], operand_terms: tuple[tuple[SearchQueryTerm, ...], ...]
) -> tuple[tuple[SearchQueryTerm, ...], ...]:
    terms = tuple(
        term
        for index in sorted(unit)
        for term in operand_terms[index]
        if not term.is_excluded
    )
    if len(unit) == 1:
        return tuple((term,) for term in terms)
    return (terms,)


def _get_checked_distance(connector: _Connector) -> int:
    if connector.distance is None:
        raise ValueError("a same-paragraph connector has no distance to check")
    return connector.distance


def _get_resolution_after_connector(
    resolution: _ConnectorResolution,
    indexed_connector: tuple[int, _Connector],
    operand_terms: tuple[tuple[SearchQueryTerm, ...], ...],
) -> _ConnectorResolution:
    index, connector = indexed_connector
    right_unit = (
        frozenset((index + 1,))
        if connector.is_negated
        else resolution.unit_indexes[index + 1]
    )
    proximities = tuple(
        SearchQueryProximity(
            left_terms=left_terms,
            right_terms=right_terms,
            distance=_get_checked_distance(connector),
            is_ordered=connector.is_ordered,
            is_negated=connector.is_negated,
        )
        for left_terms in _get_proximity_sides(
            resolution.unit_indexes[index], operand_terms
        )
        for right_terms in _get_proximity_sides(right_unit, operand_terms)
    )
    if connector.is_negated:
        return _ConnectorResolution(
            unit_indexes=resolution.unit_indexes,
            proximities=resolution.proximities + proximities,
            negated_operand_indexes=resolution.negated_operand_indexes | {index + 1},
        )
    merged_unit = resolution.unit_indexes[index] | resolution.unit_indexes[index + 1]
    return _ConnectorResolution(
        unit_indexes=tuple(
            merged_unit if unit_index in merged_unit else unit
            for unit_index, unit in enumerate(resolution.unit_indexes)
        ),
        proximities=resolution.proximities + proximities,
        negated_operand_indexes=resolution.negated_operand_indexes,
    )


# NOTE: connectors resolve from the smallest distance, same distance left to right, and each one merges its two sides into a unit whose words take part in the next; Postgres's own nesting would measure from the end of the first match only
def _get_connector_resolution(
    operand_terms: tuple[tuple[SearchQueryTerm, ...], ...],
    separators: tuple[Optional[_Connector], ...],
) -> _ConnectorResolution:
    indexed_connectors = sorted(
        (
            (index, connector)
            for index, connector in enumerate(separators)
            if connector is not None and connector.distance is not None
        ),
        key=lambda indexed_connector: (
            indexed_connector[1].distance,
            indexed_connector[0],
        ),
    )
    return reduce(
        lambda resolution, indexed_connector: _get_resolution_after_connector(
            resolution, indexed_connector, operand_terms
        ),
        indexed_connectors,
        _ConnectorResolution(
            unit_indexes=tuple(
                frozenset((index,)) for index in range(len(operand_terms))
            ),
            proximities=(),
            negated_operand_indexes=frozenset(),
        ),
    )


def _get_combined_alternative(
    combination: tuple[_OperandAlternative, ...],
    separators: tuple[Optional[_Connector], ...],
    excluded_units: tuple[SearchQueryExcludedUnit, ...],
) -> _OperandAlternative:
    resolution = _get_connector_resolution(
        tuple(alternative.terms for alternative in combination), separators
    )
    # NOTE: a negated connector's right word need not be in the paragraph at all, so it is not a required term unless another connector joined it to a unit
    return _OperandAlternative(
        terms=tuple(
            term
            for index, alternative in enumerate(combination)
            if index not in resolution.negated_operand_indexes
            or len(resolution.unit_indexes[index]) > 1
            for term in alternative.terms
        ),
        proximities=tuple(
            proximity
            for alternative in combination
            for proximity in alternative.proximities
        )
        + resolution.proximities,
        excluded_units=tuple(
            excluded_unit
            for alternative in combination
            for excluded_unit in alternative.excluded_units
        )
        + excluded_units,
    )


_LEFT_OUT_ALTERNATIVE = _OperandAlternative(terms=(), proximities=(), excluded_units=())


def _get_negated_chain(
    start_index: int, separators: tuple[Optional[_Connector], ...]
) -> frozenset[int]:
    end_index = next(
        (
            index
            for index in range(start_index, len(separators))
            if separators[index] is None
        ),
        len(separators),
    )
    return frozenset(range(start_index, end_index + 1))


def _get_excluded_unit(
    chain_combination: tuple[_OperandAlternative, ...],
    chain_separators: tuple[Optional[_Connector], ...],
) -> SearchQueryExcludedUnit:
    operand_terms = (
        tuple(_get_negated_term(term) for term in chain_combination[0].terms),
        *(alternative.terms for alternative in chain_combination[1:]),
    )
    resolution = _get_connector_resolution(operand_terms, chain_separators)
    return SearchQueryExcludedUnit(
        terms=tuple(term for terms in operand_terms for term in terms),
        proximities=tuple(
            proximity
            for alternative in chain_combination
            for proximity in alternative.proximities
        )
        + resolution.proximities,
    )


# NOTE: leaving out a unit leaves out every reading of it, so the ORs inside a left-out unit become several excluded units that every group carries, not several groups
def _get_clause_list_alternatives(
    clause_alternatives: tuple[tuple[_OperandAlternative, ...], ...],
    separators: tuple[Optional[_Connector], ...],
    negated_chain_start_indexes: tuple[int, ...],
) -> tuple[_OperandAlternative, ...]:
    negated_chains = tuple(
        _get_negated_chain(start_index, separators)
        for start_index in negated_chain_start_indexes
    )
    negated_chain_indexes = frozenset[int]().union(*negated_chains)
    excluded_units = tuple(
        _get_excluded_unit(
            chain_combination, separators[min(negated_chain) : max(negated_chain)]
        )
        for negated_chain in negated_chains
        for chain_combination in product(
            *(clause_alternatives[index] for index in sorted(negated_chain))
        )
    )
    return tuple(
        _get_combined_alternative(
            combination,
            tuple(
                None if index in negated_chain_indexes else separator
                for index, separator in enumerate(separators)
            ),
            excluded_units,
        )
        for combination in product(
            *(
                (_LEFT_OUT_ALTERNATIVE,)
                if index in negated_chain_indexes
                else alternatives
                for index, alternatives in enumerate(clause_alternatives)
            )
        )
    )


# NOTE: a bracket is an AND of clauses of alternatives, so leaving it out is an OR of groups that each leave out every alternative of one clause; connectors inside an excluded bracket have no reading in the brief and read as AND
def _get_operand_alternatives(
    operand: SearchQueryTerm | _Bracket,
) -> tuple[_OperandAlternative, ...]:
    if isinstance(operand, SearchQueryTerm):
        return (
            _OperandAlternative(terms=(operand,), proximities=(), excluded_units=()),
        )
    if operand.is_excluded:
        return tuple(
            _OperandAlternative(
                terms=tuple(_get_negated_term(term) for term in clause),
                proximities=(),
                excluded_units=(),
            )
            for clause in operand.clauses
        )
    return _get_clause_list_alternatives(
        tuple(
            tuple(
                _OperandAlternative(terms=(term,), proximities=(), excluded_units=())
                for term in clause
            )
            for clause in operand.clauses
        ),
        operand.separators,
        operand.negated_chain_start_indexes,
    )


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


def _get_required_operand(
    operand: SearchQueryTerm | _Bracket,
) -> SearchQueryTerm | _Bracket:
    if isinstance(operand, SearchQueryTerm):
        return _get_required_term(operand)
    return replace(
        operand,
        clauses=tuple(
            tuple(_get_required_term(term) for term in clause)
            for clause in operand.clauses
        ),
    )


def _get_all_search_query_groups(query: str) -> tuple[SearchQueryGroup, ...]:
    clause_list = _get_parsed_search_query(query).clause_list
    return tuple(
        SearchQueryGroup(
            terms=alternative.terms,
            proximities=alternative.proximities,
            excluded_units=alternative.excluded_units,
        )
        for alternative in _get_clause_list_alternatives(
            tuple(
                tuple(
                    alternative
                    for operand in clause
                    for alternative in _get_operand_alternatives(
                        _get_required_operand(operand)
                        if clause_index in clause_list.required_clause_indexes
                        else operand
                    )
                )
                for clause_index, clause in enumerate(clause_list.clauses)
            ),
            tuple(clause_list.separators),
            tuple(clause_list.negated_chain_start_indexes),
        )
    )


def get_search_query_group_count(query: str) -> int:
    return prod(
        sum(_get_operand_group_count(operand) for operand in clause)
        for clause in _get_search_query_clauses(query)
    )


def _get_all_group_proximities(
    group: SearchQueryGroup,
) -> tuple[SearchQueryProximity, ...]:
    return group.proximities + tuple(
        proximity
        for excluded_unit in group.excluded_units
        for proximity in excluded_unit.proximities
    )


def is_distance_checked_in_query(query: str) -> bool:
    return any(
        _get_all_group_proximities(group) != ()
        for group in _get_all_search_query_groups(query)
    )


# NOTE: a spelling with a shared stem, a hyphen or two words costs a phrase or a row check in the search, and ts_headline would mark it by stem and mark each part wherever it stands ("well" for "well-being"), so it is marked by a pattern, as a quoted word is
def _is_phrase_or_checked_form(term: SearchQueryTerm) -> bool:
    return term.held_words_pattern != "" or term.is_phrase or _HYPHEN in term.words[0]


def _get_phrase_or_checked_spelling_count(
    groups: tuple[SearchQueryGroup, ...],
) -> int:
    return sum(
        _is_phrase_or_checked_form(added_term)
        for group in groups
        for term in group.terms
        for added_term in term.added_terms
    )


def get_search_query_groups(query: str) -> tuple[SearchQueryGroup, ...]:
    groups = tuple(
        group
        for group in _get_all_search_query_groups(query)
        if _is_group_searchable(group.terms)
    )
    # NOTE: a search with a distance connector keeps every word as typed, because each added spelling would multiply the phrase checks the connector runs; so does one of more than four alternatives, because brackets repeat every spelling in each of them, and on the desktop copy eight alternatives with two-word spellings took 6 s
    if is_distance_checked_in_query(query) or len(groups) > _MAX_SPELLED_GROUP_COUNT:
        return groups
    spelled_groups = tuple(
        replace(
            group,
            terms=tuple(
                _get_term_with_added_terms(term, query) for term in group.terms
            ),
        )
        for group in groups
    )
    # NOTE: each two-word, hyphenated or checked spelling is checked again in every alternative that holds its word; on the desktop copy two took 0.7 to 1.7 s across two alternatives and eight took 4 s
    if (
        _get_phrase_or_checked_spelling_count(spelled_groups)
        > _MAX_PHRASE_OR_CHECKED_SPELLING_COUNT
    ):
        return groups
    return spelled_groups


@dataclass(frozen=True)
class AddedForm:
    typed_word: str
    added_form: str
    is_added_form_more_common: bool


def _is_added_form_more_common(typed_word: str) -> bool:
    return next(
        spelling_variant.added_paragraph_count > spelling_variant.typed_paragraph_count
        for spelling_variant in SPELLING_VARIANTS
        if typed_word in spelling_variant.typed_words.split()
    )


def get_added_forms(query: str) -> tuple[AddedForm, ...]:
    return tuple(
        dict.fromkeys(
            AddedForm(
                typed_word=term.words[0],
                added_form=_get_other_spelling(term.words[0].lower()),
                is_added_form_more_common=_is_added_form_more_common(
                    term.words[0].lower()
                ),
            )
            for group in get_search_query_groups(query)
            for term in group.terms
            if term.added_terms != ()
        )
    )


def is_connector_without_operand_in_query(query: str) -> bool:
    return _get_parsed_search_query(query).is_connector_without_operand_read


def is_short_wildcard_root_in_query(query: str) -> bool:
    return _get_parsed_search_query(query).is_short_wildcard_root_read


def _get_direction_count(proximity: SearchQueryProximity) -> int:
    if proximity.is_ordered:
        return _ORDERED_DIRECTION_COUNT
    return _EITHER_ORDER_DIRECTION_COUNT


# NOTE: each distance k up to the connector's distance is one phrase check per pair of words, in one or both orders, and the checks of every group are run, left-out units included, so the cost is their sum
def get_search_query_distance_check_count(query: str) -> int:
    return sum(
        len(proximity.left_terms)
        * len(proximity.right_terms)
        * proximity.distance
        * _get_direction_count(proximity)
        for group in _get_all_search_query_groups(query)
        for proximity in _get_all_group_proximities(group)
    )


def _is_wildcard_in_proximity(proximity: SearchQueryProximity) -> bool:
    return any(
        term.is_wildcard for term in (*proximity.left_terms, *proximity.right_terms)
    )


# NOTE: a wildcard is placed by its prefilter, which is wider than the word it stands for, so under a negation it would leave out paragraphs the reader did not exclude (house NOT w/5 housing! would drop house near houses)
def is_wildcard_in_negated_proximity_in_query(query: str) -> bool:
    return any(
        any(
            _is_wildcard_in_proximity(proximity)
            for proximity in group.proximities
            if proximity.is_negated
        )
        or any(
            term.is_wildcard
            for excluded_unit in group.excluded_units
            for term in excluded_unit.terms
        )
        for group in _get_all_search_query_groups(query)
    )


def is_wildcard_word_in_query(query: str) -> bool:
    return any(
        term.is_wildcard
        for clause in _get_search_query_clauses(query)
        for operand in clause
        for term in _get_operand_terms(operand)
    )


def _get_negated_chain_indexes(
    separators: tuple[Optional[_Connector], ...],
    negated_chain_start_indexes: tuple[int, ...],
) -> frozenset[int]:
    return frozenset[int]().union(
        *(
            _get_negated_chain(start_index, separators)
            for start_index in negated_chain_start_indexes
        )
    )


def _get_operand_terms_outside_negated_chains(
    operand: SearchQueryTerm | _Bracket,
) -> tuple[SearchQueryTerm, ...]:
    if isinstance(operand, SearchQueryTerm) or operand.is_excluded:
        return _get_operand_terms(operand)
    negated_chain_indexes = _get_negated_chain_indexes(
        operand.separators, operand.negated_chain_start_indexes
    )
    return tuple(
        term
        for index, clause in enumerate(operand.clauses)
        if index not in negated_chain_indexes
        for term in clause
    )


# NOTE: read from the clauses rather than the groups, because it runs before the group count is checked; every term lands in at least one group, so the answer is the same
def is_query_only_excluded_words(query: str) -> bool:
    clause_list = _get_parsed_search_query(query).clause_list
    negated_chain_indexes = _get_negated_chain_indexes(
        tuple(clause_list.separators), tuple(clause_list.negated_chain_start_indexes)
    )
    terms = [
        term
        for clause in clause_list.clauses
        for operand in clause
        for term in _get_operand_terms(operand)
    ]
    # NOTE: a unit left out by an exclusion before a connector is left out whole, so its words count as excluded
    return terms != [] and all(
        term.is_excluded
        for index, clause in enumerate(clause_list.clauses)
        if index not in negated_chain_indexes
        for operand in clause
        for term in _get_operand_terms_outside_negated_chains(operand)
    )


def get_excluded_term_groups(query: str) -> tuple[SearchQueryGroup, ...]:
    return tuple(
        SearchQueryGroup(
            terms=tuple(term for term in group.terms if term.is_excluded),
            excluded_units=group.excluded_units,
        )
        for group in _get_all_search_query_groups(query)
        if any(term.is_excluded for term in group.terms) or group.excluded_units != ()
    )


def is_quote_in_query(query: str) -> bool:
    return _QUOTE in _get_query_to_parse(query)


def _is_operator_word(word: str, is_operator_word_read: bool) -> bool:
    return (
        word.startswith(_EXCLUDED_PREFIX)
        or word == _EXCLUDING_SYMBOL
        or _CONNECTOR.fullmatch(word) is not None
        or _get_wildcard_word_match(word) is not None
        or _EXACT_WORD_MARK.match(word) is not None
        or (
            is_operator_word_read
            and (
                word == _OR_OPERATOR or word == _NOT_OPERATOR or word == _NEAR_OPERATOR
            )
        )
    )


# NOTE: the same rule as hasSearchOperatorWord in app/src/lib/searchQuery.ts, so the page text and the app's search page show the same note when nothing matches
def is_operator_word_in_query(query: str) -> bool:
    is_operator_word_read = not _is_query_a_title_in_capitals(query)
    return any(_is_operator_word(word, is_operator_word_read) for word in query.split())


def is_quoted_or_query(query: str) -> bool:
    return len(get_search_query_groups(query)) > 1 and is_quote_in_query(query)


def is_hyphenated_word_in_query(query: str) -> bool:
    return any(
        _HYPHEN in word
        for group in get_search_query_groups(query)
        for term in group.terms
        if not term.is_excluded
        for form in get_term_forms(term)
        for word in form.words
    )


def is_checked_spelling_in_query(query: str) -> bool:
    return any(
        added_term.held_words_pattern != ""
        for group in get_search_query_groups(query)
        for term in group.terms
        for added_term in term.added_terms
    )


def is_phrase_spelling_in_query(query: str) -> bool:
    return any(
        form.is_phrase or _HYPHEN in form.words[0]
        for group in get_search_query_groups(query)
        for term in group.terms
        if term.added_terms != ()
        for form in get_term_forms(term)
    )


def is_quote_or_punctuated_word_in_query(query: str) -> bool:
    return is_quote_in_query(query) or any(
        _PUNCTUATION_INSIDE_WORD.search(word) is not None
        for group in get_search_query_groups(query)
        for term in group.terms
        if not term.is_excluded
        for form in get_term_forms(term)
        for word in form.words
    )


def _get_websearch_term(term: SearchQueryTerm) -> str:
    words = _WORD_SEPARATOR.join(term.words)
    if term.is_quoted or term.is_phrase:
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
        if (not term.is_quoted or not term.is_excluded) and not term.is_wildcard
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
            if (not term.is_quoted or not term.is_excluded) and not term.is_wildcard
        )
        for group in groups
    )


def get_websearch_query(groups: tuple[SearchQueryGroup, ...]) -> str:
    return _WEBSEARCH_OR.join(
        get_group_websearch_query(group.terms) for group in groups
    )


# NOTE: a quoted term that is one word of two to five capitals asks for capitals, so "IPOS" leaves out IPOs (ADR 0017); a longer term ignores case, because "LEE Kuan Yew" and "8 PM" are typed in capitals the record does not print
def is_capitals_term(words: tuple[str, ...]) -> bool:
    return (
        len(words) == 1
        and _MIN_CAPITALS_TERM_LETTER_COUNT
        <= len(words[0])
        <= _MAX_CAPITALS_TERM_LETTER_COUNT
        and words[0].isalpha()
        and words[0].isupper()
    )


def get_exact_form_pattern(words: tuple[str, ...]) -> str:
    return (
        _EXACT_FORM_START
        + _EXACT_FORM_WORD_SEPARATOR.join(
            _APOSTROPHES.sub(_EXACT_FORM_APOSTROPHE, re.escape(word)) for word in words
        )
        + _EXACT_FORM_END
    )


def get_held_words_pattern(term: SearchQueryTerm) -> str:
    return (
        _WILDCARD_WORD_START
        + _NON_CAPTURING_GROUP_START
        + term.held_words_pattern
        + _GROUP_END
        + _WILDCARD_WORD_END
    )


def get_marking_pattern(term: SearchQueryTerm) -> str:
    if term.held_words_pattern != "":
        return get_held_words_pattern(term)
    parts = [
        part for word in term.words for part in _HYPHEN_BETWEEN_LETTERS.split(word)
    ]
    return (
        _WILDCARD_WORD_START
        + _EXACT_FORM_WORD_SEPARATOR.join(
            re.escape(part) for part in [*parts[:-1], parts[-1].removesuffix("s")]
        )
        + _WILDCARD_ANY_LETTERS
    )


# NOTE: the Postgres pattern with its character classes in Python's spelling, so marking follows the search's rule
def _get_python_pattern(pattern: str, flags: re.RegexFlag) -> re.Pattern[str]:
    return re.compile(
        pattern.replace(
            _POSTGRES_NON_WORD_CHARACTER, _PYTHON_NON_WORD_CHARACTER
        ).replace(_POSTGRES_WORD_CHARACTER, _PYTHON_WORD_CHARACTER),
        flags,
    )


def get_python_exact_form_pattern(words: tuple[str, ...]) -> re.Pattern[str]:
    return _get_python_pattern(
        get_exact_form_pattern(words),
        re.NOFLAG if is_capitals_term(words) else re.IGNORECASE,
    )


def get_python_marking_pattern(term: SearchQueryTerm) -> re.Pattern[str]:
    if term.is_quoted:
        return get_python_exact_form_pattern(term.words)
    return _get_python_pattern(get_marking_pattern(term), re.IGNORECASE)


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


# NOTE: the stop words the word list leaves out are matched here by the wildcard's own pattern, in Python's spelling of its classes; a root such as the! reads a stop word through the paragraph's other words, which a word-by-word list cannot see
def is_wildcard_matching_stop_word(term: SearchQueryTerm) -> bool:
    pattern = _get_python_wildcard_pattern(term)
    return any(pattern.search(word) is not None for word in _STOP_WORDS)


def get_quoted_terms(
    groups: tuple[SearchQueryGroup, ...],
) -> tuple[SearchQueryTerm, ...]:
    # NOTE: a bracket repeats each term outside it in every group, so each term is listed once
    return tuple(
        dict.fromkeys(
            term
            for group in groups
            for term in group.terms
            if term.is_quoted and not term.is_excluded
        )
    )


def get_unquoted_terms(
    groups: tuple[SearchQueryGroup, ...],
) -> tuple[SearchQueryTerm, ...]:
    return tuple(
        dict.fromkeys(
            term
            for group in groups
            for term in group.terms
            if not term.is_quoted and not term.is_excluded
        )
    )


def get_headline_marked_terms(
    groups: tuple[SearchQueryGroup, ...],
) -> tuple[SearchQueryTerm, ...]:
    return tuple(
        dict.fromkeys(
            form
            for term in get_unquoted_terms(groups)
            for form in get_term_forms(term)
            if term.added_terms == () or not _is_phrase_or_checked_form(form)
        )
    )


def get_pattern_marked_terms(
    groups: tuple[SearchQueryGroup, ...],
) -> tuple[SearchQueryTerm, ...]:
    return (
        *get_quoted_terms(groups),
        *dict.fromkeys(
            form
            for term in get_unquoted_terms(groups)
            if term.added_terms != ()
            for form in get_term_forms(term)
            if _is_phrase_or_checked_form(form)
        ),
    )


def get_stemmed_websearch_query(groups: tuple[SearchQueryGroup, ...]) -> str:
    return _WEBSEARCH_OR.join(
        dict.fromkeys(
            _get_websearch_term(term)
            for term in get_headline_marked_terms(groups)
            if not term.is_wildcard
        )
    )


def get_wildcard_terms(
    groups: tuple[SearchQueryGroup, ...],
) -> tuple[SearchQueryTerm, ...]:
    # NOTE: a bracket repeats each term outside it in every group, so each term is listed once
    return tuple(
        dict.fromkeys(
            term
            for group in groups
            for term in group.terms
            if term.is_wildcard and not term.is_excluded
        )
    )


def get_wildcard_words_pattern(groups: tuple[SearchQueryGroup, ...]) -> str:
    return _PATTERN_ALTERNATIVE.join(
        _NON_CAPTURING_GROUP_START + get_wildcard_pattern(term) + _GROUP_END
        for term in get_wildcard_terms(groups)
    )


def get_positive_search_query_group(group: SearchQueryGroup) -> SearchQueryGroup:
    return SearchQueryGroup(
        terms=tuple(term for term in group.terms if not term.is_excluded),
        proximities=tuple(
            proximity for proximity in group.proximities if not proximity.is_negated
        ),
    )


def _get_group_wildcard_terms(group: SearchQueryGroup) -> tuple[SearchQueryTerm, ...]:
    return tuple(
        term
        for term in (
            *group.terms,
            *(
                proximity_term
                for proximity in _get_all_group_proximities(group)
                for proximity_term in (*proximity.left_terms, *proximity.right_terms)
            ),
            *(
                unit_term
                for excluded_unit in group.excluded_units
                for unit_term in excluded_unit.terms
            ),
        )
        if term.is_wildcard
    )


# NOTE: a lone wildcard word needs no guard, because its own prefilter never holds a lexeme both as a prefix and whole; beside any other word, connector or left-out unit it can, wherever the wildcard sits, a negated connector's right operand included
def is_wildcard_word_beside_another_term(groups: tuple[SearchQueryGroup, ...]) -> bool:
    return any(_get_group_wildcard_terms(group) != () for group in groups) and (
        len(groups) != 1
        or len(groups[0].terms) > 1
        or groups[0].proximities != ()
        or groups[0].excluded_units != ()
    )


@dataclass(frozen=True)
class ReportSearchUnit:
    terms: tuple[SearchQueryTerm, ...]
    proximities: tuple[SearchQueryProximity, ...]
    lexemes: tuple[str, ...]
    is_paragraph_scoped: bool
    form_units: tuple["ReportSearchUnit", ...] = ()


# NOTE: a word read in more than one spelling is found by any one of them, so each spelling is a unit of its own inside the word's unit, which counts once
def get_form_units(unit: ReportSearchUnit) -> tuple[ReportSearchUnit, ...]:
    return unit.form_units or (unit,)


@dataclass(frozen=True)
class ReportSearchGroup:
    counted_units: tuple[ReportSearchUnit, ...]
    required_units: tuple[ReportSearchUnit, ...]
    excluded_units: tuple[ReportSearchUnit, ...]
    min_counted_unit_count: int
    is_word_list_skipped: bool = False
    is_required_wording_check_skipped: bool = False

    @property
    def positive_units(self) -> tuple[ReportSearchUnit, ...]:
        return (*self.counted_units, *self.required_units)


_ALL_REPORTS_GROUP = ReportSearchGroup(
    counted_units=(), required_units=(), excluded_units=(), min_counted_unit_count=0
)


def _get_positive_term(term: SearchQueryTerm) -> SearchQueryTerm:
    if not term.is_excluded:
        return term
    return replace(term, is_excluded=False)


def _get_term_reading_websearch_query(term: SearchQueryTerm) -> str:
    if term.is_quoted or term.is_phrase:
        return _QUOTE + _WORD_SEPARATOR.join(term.words) + _QUOTE
    return _WORD_SEPARATOR.join(term.words)


def _get_proximity_terms(
    proximity: SearchQueryProximity,
) -> tuple[SearchQueryTerm, ...]:
    return (*proximity.left_terms, *proximity.right_terms)


def _is_term_shared(
    connected_proximities: tuple[SearchQueryProximity, ...],
    terms: frozenset[SearchQueryTerm],
) -> bool:
    return any(
        term in terms
        for proximity in connected_proximities
        for term in _get_proximity_terms(proximity)
    )


def _get_connected_proximities_with(
    all_connected_proximities: tuple[tuple[SearchQueryProximity, ...], ...],
    proximity: SearchQueryProximity,
) -> tuple[tuple[SearchQueryProximity, ...], ...]:
    terms = frozenset(_get_proximity_terms(proximity))
    return (
        *(
            connected_proximities
            for connected_proximities in all_connected_proximities
            if not _is_term_shared(connected_proximities, terms)
        ),
        (
            *(
                connected_proximity
                for connected_proximities in all_connected_proximities
                if _is_term_shared(connected_proximities, terms)
                for connected_proximity in connected_proximities
            ),
            proximity,
        ),
    )


# NOTE: connectors that share a word are one unit, so "a /3 b /5 c" must hold in one paragraph as it does in paragraph search
def _get_all_connected_proximities(
    proximities: tuple[SearchQueryProximity, ...],
) -> tuple[tuple[SearchQueryProximity, ...], ...]:
    return reduce(_get_connected_proximities_with, proximities, ())


def get_tsquery_lexemes(tsquery_text: str) -> tuple[str, ...]:
    return tuple(
        sorted(
            {
                _TSQUERY_ESCAPE.sub(lambda escape: escape.group(0)[0], lexeme.group(1))
                for lexeme in _TSQUERY_LEXEME.finditer(tsquery_text)
            }
        )
    )


def _get_term_unit(
    term: SearchQueryTerm, websearch_query_to_tsquery_text: dict[str, str]
) -> Optional[ReportSearchUnit]:
    positive_term = _get_positive_term(term)
    if positive_term.added_terms != ():
        form_units = tuple(
            unit
            for form in get_term_forms(positive_term)
            for unit in (_get_term_unit(form, websearch_query_to_tsquery_text),)
            if unit is not None
        )
        return ReportSearchUnit(
            terms=(positive_term,),
            proximities=(),
            lexemes=tuple(
                sorted({lexeme for unit in form_units for lexeme in unit.lexemes})
            ),
            is_paragraph_scoped=any(unit.is_paragraph_scoped for unit in form_units),
            form_units=form_units,
        )
    tsquery_text = websearch_query_to_tsquery_text[
        _get_term_reading_websearch_query(positive_term)
    ]
    # NOTE: a word of stop words alone matches nothing in paragraph search either, so it neither counts nor excludes; a wildcard keeps its prefix whatever its letters read as
    if tsquery_text == "" and not positive_term.is_wildcard:
        return None
    return ReportSearchUnit(
        terms=(positive_term,),
        proximities=(),
        lexemes=get_tsquery_lexemes(tsquery_text),
        # NOTE: the report vector keeps no position past 16,383 and at most 256 a word, so anything checked by position is checked in one paragraph or the title, as paragraph search checks it
        is_paragraph_scoped=positive_term.is_quoted
        or positive_term.is_wildcard
        or positive_term.held_words_pattern != ""
        or positive_term.split_words != ()
        or _TSQUERY_PHRASE_OPERATOR in tsquery_text,
    )


def _get_connector_unit(
    group_terms: tuple[SearchQueryTerm, ...],
    connected_proximities: tuple[SearchQueryProximity, ...],
    websearch_query_to_tsquery_text: dict[str, str],
) -> ReportSearchUnit:
    proximity_terms = frozenset(
        term
        for proximity in connected_proximities
        for term in _get_proximity_terms(proximity)
    )
    terms = tuple(
        dict.fromkeys(term for term in group_terms if term in proximity_terms)
    )
    return ReportSearchUnit(
        terms=terms,
        proximities=connected_proximities,
        lexemes=tuple(
            sorted(
                {
                    lexeme
                    for term in terms
                    for lexeme in get_tsquery_lexemes(
                        websearch_query_to_tsquery_text[
                            _get_term_reading_websearch_query(term)
                        ]
                    )
                }
            )
        ),
        is_paragraph_scoped=True,
    )


def _get_left_out_unit(excluded_unit: SearchQueryExcludedUnit) -> ReportSearchUnit:
    return ReportSearchUnit(
        terms=excluded_unit.terms,
        proximities=excluded_unit.proximities,
        lexemes=(),
        is_paragraph_scoped=True,
    )


def _get_spelled_out_citations(query: str) -> frozenset[str]:
    query_with_exact_words_quoted = _get_query_with_exact_words_quoted(query)
    return frozenset(
        _get_spelled_out_citation_words(citation).lower()
        for citation in _PROVISION_CITATION.finditer(query_with_exact_words_quoted)
        if not _is_inside_quotes(query_with_exact_words_quoted, citation.start())
    )


def _is_required_term(term: SearchQueryTerm, counted_citations: frozenset[str]) -> bool:
    if term.is_wildcard or term.is_required:
        return True
    return (
        term.is_quoted
        and _WORD_SEPARATOR.join(term.words).lower() not in counted_citations
    )


# NOTE: "most of the words" is more than half of the counted words: 1 of 1, 2 of 2, 2 of 3, 3 of 4
def _get_min_counted_unit_count(counted_unit_count: int) -> int:
    if counted_unit_count == 0:
        return 0
    return counted_unit_count // 2 + 1


def _get_report_search_group(
    group: SearchQueryGroup,
    websearch_query_to_tsquery_text: dict[str, str],
    spelled_out_citations: frozenset[str],
) -> Optional[ReportSearchGroup]:
    proximity_terms = frozenset(
        term
        for proximity in group.proximities
        for term in _get_proximity_terms(proximity)
    )
    term_units = [
        (term, unit)
        for term in group.terms
        if term not in proximity_terms
        for unit in (_get_term_unit(term, websearch_query_to_tsquery_text),)
        if unit is not None
    ]
    # NOTE: a citation the search spelled out ("s 9A" read as "section 9A") counts as one of the words when a plain word stands beside it, because a debate on a Bill need not print the section it amends; alone it stays a phrase alone, which finds the same reports by the faster path
    counted_citations = (
        spelled_out_citations
        if any(
            not term.is_excluded and not _is_required_term(term, _NO_CITATIONS)
            for term, _unit in term_units
        )
        else _NO_CITATIONS
    )
    counted_units = tuple(
        unit
        for term, unit in term_units
        if not term.is_excluded and not _is_required_term(term, counted_citations)
    )
    required_units = (
        *(
            unit
            for term, unit in term_units
            if not term.is_excluded and _is_required_term(term, counted_citations)
        ),
        *(
            _get_connector_unit(
                group.terms, connected_proximities, websearch_query_to_tsquery_text
            )
            for connected_proximities in _get_all_connected_proximities(
                group.proximities
            )
        ),
    )
    if counted_units == () and required_units == ():
        return None
    return ReportSearchGroup(
        counted_units=counted_units,
        required_units=required_units,
        excluded_units=(
            *(unit for term, unit in term_units if term.is_excluded),
            *(
                _get_left_out_unit(excluded_unit)
                for excluded_unit in group.excluded_units
            ),
        ),
        min_counted_unit_count=_get_min_counted_unit_count(len(counted_units)),
    )


def get_report_search_websearch_queries(query: str) -> tuple[str, ...]:
    return tuple(
        dict.fromkeys(
            _get_term_reading_websearch_query(_get_positive_term(form))
            for group in get_search_query_groups(query)
            for term in (
                *group.terms,
                *(
                    proximity_term
                    for proximity in group.proximities
                    for proximity_term in _get_proximity_terms(proximity)
                ),
            )
            for form in get_term_forms(term)
        )
    )


# NOTE: each plain word of the query with the readings that find it, any one of them enough: the word as typed, each other spelling read with it and, for a hyphenated word, its parts written apart. A quoted, wildcard or left-out word is not a plain word
def get_plain_word_to_websearch_queries(query: str) -> dict[str, tuple[str, ...]]:
    lowercase_word_to_term = {
        term.words[0].lower(): term
        for group in get_search_query_groups(query)
        for term in (
            *group.terms,
            *(
                proximity_term
                for proximity in group.proximities
                for proximity_term in _get_proximity_terms(proximity)
            ),
        )
        if not (term.is_quoted or term.is_excluded or term.is_wildcard)
    }
    return {
        term.words[0]: tuple(
            dict.fromkeys(
                websearch_query
                for form in get_term_forms(term)
                for websearch_query in (
                    _get_term_reading_websearch_query(form),
                    _WORD_SEPARATOR.join(form.split_words),
                )
                if websearch_query != ""
            )
        )
        for term in lowercase_word_to_term.values()
    }


# NOTE: no words is no condition, so every report the filters keep is found, as the title search lists them; words that are all stop words find nothing, as paragraph search finds nothing
def get_report_search_groups(
    query: str, websearch_query_to_tsquery_text: dict[str, str]
) -> tuple[ReportSearchGroup, ...]:
    if query.strip() == "":
        return (_ALL_REPORTS_GROUP,)
    spelled_out_citations = _get_spelled_out_citations(query)
    return tuple(
        report_search_group
        for group in get_search_query_groups(query)
        for report_search_group in (
            _get_report_search_group(
                group, websearch_query_to_tsquery_text, spelled_out_citations
            ),
        )
        if report_search_group is not None
    )
