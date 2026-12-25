import re
from collections.abc import Iterable
from dataclasses import dataclass

from sqlalchemy import Integer, Text, column, values
from sqlmodel import select
from sqlmodel.sql.expression import Select

from utils.marked_words import (
    MarkSpan,
    get_mark_spans,
    get_text_with_marks,
    get_text_without_marks,
)
from utils.search_query import SearchQueryTerm
from utils.text_search import HIGHLIGHT_ALL_OPTIONS, get_headline

_MARK_START = "<mark>"
_MARK_END = "</mark>"
_ELLIPSIS = "…"
_WORD_SEPARATOR = " "
MAX_SNIPPET_WORDS = 60
_WORDS_BEFORE_FIRST_MATCH = 15
_WORDS_BETWEEN_MATCHES_OF_ONE_PHRASE = 3
# NOTE: a full stop ends a sentence unless the word before it is one of these, as in "Mr. Lee", "No. 5", "s. 33", "Rs. 500" or "10 a.m. The House"; a capital letter alone is an initial, as in "J. Y. Pillay"
_ABBREVIATIONS = (
    "Mr|Mrs|Ms|Mdm|Messrs|Dr|Prof|Assoc|Hon|Rev|St|Mt|Col|Gen|Capt|Lt|Maj|Sgt|Adm"
    "|Sen|Gov|Pte|Ald|No|Nos|Rs|Fig|Vol|Para|Paras|Art|Arts|Sec|Secs|Reg|Regs|Sch"
    "|Cap|Co|Inc|Ltd|Corp|Jr|Sr|vs|etc|cf|approx|ss|s|a\\.m|p\\.m|e\\.g|i\\.e"
)
_ABBREVIATION_BEFORE_FULL_STOP = re.compile(rf"(?:^|[\s(\[\"'“‘])(?:{_ABBREVIATIONS})$")
_INITIAL_BEFORE_FULL_STOP = re.compile(r"(?:^|[\s(\[\"'“‘])[A-Z]$")
_SENTENCE_END = re.compile(r"[.!?][\"')\]”’*_]*(\s+)(?=\S)")
_LINE_BREAK = re.compile(r"[ \t]*\n\s*")
_MARKED_WORD = re.compile(rf"{_MARK_START}(.*?){_MARK_END}")


@dataclass(frozen=True)
class FirstMatchSentence:
    text: str
    next_sentence_text: str
    match_word_index: int


def _is_sentence_end(text: str, end_match: re.Match[str]) -> bool:
    next_character = text[end_match.end()]
    if next_character.islower():
        return False
    if text[end_match.start()] != ".":
        return True
    word_before = text[: end_match.start()]
    if _INITIAL_BEFORE_FULL_STOP.search(word_before):
        return False
    return _ABBREVIATION_BEFORE_FULL_STOP.search(word_before) is None


def _get_sentence_starts(text: str) -> list[int]:
    starts = [
        end_match.end(1)
        for end_match in _SENTENCE_END.finditer(text)
        if _is_sentence_end(text, end_match)
    ]
    line_starts = [line_break.end() for line_break in _LINE_BREAK.finditer(text)]
    return sorted({0, *starts, *line_starts})


def _get_match_word_index(text_before_match: str) -> int:
    is_match_inside_word = (
        text_before_match != "" and not text_before_match[-1].isspace()
    )
    return len(text_before_match.split()) - is_match_inside_word


def get_first_match_sentence(text: str, headline: str) -> FirstMatchSentence | None:
    first_mark_index = headline.find(_MARK_START)
    fragment_index = text.find(get_text_without_marks(headline))
    if first_mark_index == -1 or fragment_index == -1:
        return None
    first_match_index = fragment_index + len(
        get_text_without_marks(headline[:first_mark_index])
    )
    sentence_starts = _get_sentence_starts(text)
    start = max(start for start in sentence_starts if start <= first_match_index)
    next_starts = [start for start in sentence_starts if start > first_match_index]
    end = next_starts[0] if next_starts else len(text)
    next_end = next_starts[1] if len(next_starts) > 1 else len(text)
    return FirstMatchSentence(
        text=text[start:end].strip(),
        next_sentence_text=text[end:next_end].strip(),
        match_word_index=_get_match_word_index(text[start:first_match_index].lstrip()),
    )


def _get_mark_depth(words: list[str]) -> int:
    text = _WORD_SEPARATOR.join(words)
    return text.count(_MARK_START) - text.count(_MARK_END)


def _get_marked_word_flags(words: list[str]) -> list[bool]:
    flags = []
    depth = 0
    for word in words:
        is_in_mark = depth > 0 or _MARK_START in word
        depth += word.count(_MARK_START) - word.count(_MARK_END)
        flags.append(is_in_mark)
    return flags


def _get_run_edge(flags: list[bool], match_word_index: int, indexes: range) -> int:
    edge = match_word_index
    gap = 0
    for index in indexes:
        gap = 0 if flags[index] else gap + 1
        if gap > _WORDS_BETWEEN_MATCHES_OF_ONE_PHRASE:
            break
        if flags[index]:
            edge = index
    return edge


# NOTE: a sentence longer than the cap is cut to the cap's worth of words, starting up to 15 words before the first match and never inside the matched run, a run being marked words with at most 3 unmarked words between them; a cut side takes an ellipsis, as the transcript snippet does
def get_headline_cut_to_cap(marked_sentence: str, match_word_index: int) -> str:
    words = marked_sentence.split()
    if len(words) <= MAX_SNIPPET_WORDS:
        return marked_sentence
    flags = _get_marked_word_flags(words)
    run_end = _get_run_edge(
        flags, match_word_index, range(match_word_index, len(words))
    )
    run_start = _get_run_edge(flags, match_word_index, range(match_word_index, -1, -1))
    start = max(
        0,
        run_start - _WORDS_BEFORE_FIRST_MATCH,
        min(run_end + 1 - MAX_SNIPPET_WORDS, run_start),
    )
    end = max(start + MAX_SNIPPET_WORDS, run_end + 1)
    while end < len(words) and _get_mark_depth(words[start:end]) > 0:
        end += 1
    cut = _WORD_SEPARATOR.join(words[start:end])
    return (
        (_ELLIPSIS if start > 0 else "") + cut + (_ELLIPSIS if end < len(words) else "")
    )


def get_sentence_headline_statement(
    query: str, id_to_sentence: dict[int, FirstMatchSentence]
) -> Select:
    sentence_rows = values(
        column("id", Integer),
        column("sentence", Text),
        column("next_sentence", Text),
        name="sentence_row",
    ).data(
        [
            (row_id, sentence.text, sentence.next_sentence_text)
            for row_id, sentence in id_to_sentence.items()
        ]
    )
    return select(
        sentence_rows.c.id,
        get_headline(query, sentence_rows.c.sentence, HIGHLIGHT_ALL_OPTIONS),
        get_headline(query, sentence_rows.c.next_sentence, HIGHLIGHT_ALL_OPTIONS),
    )


def get_id_to_first_match_sentence(
    id_to_text_and_headline: dict[int, tuple[str, str]],
) -> dict[int, FirstMatchSentence]:
    return {
        row_id: sentence
        for row_id, (text, headline) in id_to_text_and_headline.items()
        if (sentence := get_first_match_sentence(text, headline)) is not None
    }


def _get_marked_words(marked_text: str) -> set[str]:
    return {word.casefold() for word in _MARKED_WORD.findall(marked_text)}


def _is_same_word_stem(word: str, other_word: str) -> bool:
    return word.startswith(other_word) or other_word.startswith(word)


def _is_adding_marked_word(marked_sentence: str, marked_next_sentence: str) -> bool:
    marked_words = _get_marked_words(marked_sentence)
    return any(
        not any(_is_same_word_stem(next_word, word) for word in marked_words)
        for next_word in _get_marked_words(marked_next_sentence)
    )


# NOTE: a next sentence that only repeats the words already marked tells the reader nothing new about why the paragraph was found
def _get_matching_sentences_headline(
    marked_sentence: str, marked_next_sentence: str
) -> str:
    if not _is_adding_marked_word(marked_sentence, marked_next_sentence):
        return marked_sentence
    marked_sentences = f"{marked_sentence}{_WORD_SEPARATOR}{marked_next_sentence}"
    if len(marked_sentences.split()) > MAX_SNIPPET_WORDS:
        return marked_sentence
    return marked_sentences


def get_id_to_matching_sentences_headline(
    rows: Iterable[tuple[int, str, str]],
) -> dict[int, str]:
    return {
        row_id: _get_matching_sentences_headline(headline, next_headline)
        for row_id, headline, next_headline in rows
    }


def get_id_to_whole_sentence_headline(
    id_to_fragment_headline: dict[int, str],
    id_to_sentence: dict[int, FirstMatchSentence],
    id_to_sentence_headline: dict[int, str],
) -> dict[int, str]:
    return {
        row_id: get_headline_cut_to_cap(
            id_to_sentence_headline[row_id], id_to_sentence[row_id].match_word_index
        )
        if row_id in id_to_sentence_headline
        else fragment_headline
        for row_id, fragment_headline in id_to_fragment_headline.items()
    }


# NOTE: ts_headline marks each word of a phrase wherever it stands, so a quoted term is marked here, by the search's own pattern; the sentence is the one with the first match of any kind
def get_quoted_term_headline(
    text: str,
    fragment_headline: str,
    unquoted_words_marked_text: str,
    quoted_terms: tuple[SearchQueryTerm, ...],
) -> str:
    spans = get_mark_spans(text, unquoted_words_marked_text, quoted_terms)
    # NOTE: a title can be listed for words its paragraphs hold, so it can match nothing itself
    if spans == ():
        return get_text_without_marks(fragment_headline)
    sentence_starts = _get_sentence_starts(text)
    start = max(start for start in sentence_starts if start <= spans[0].start)
    # NOTE: a phrase can run over a full stop or a line break, because the search lets any punctuation stand between its words; such a break does not end the sentence
    end = next(
        (
            next_start
            for next_start in sentence_starts
            if next_start > spans[0].start
            and not any(span.start < next_start < span.end for span in spans)
        ),
        len(text),
    )
    marked_sentence = get_text_with_marks(
        text[start:end],
        tuple(
            MarkSpan(span.start - start, span.end - start)
            for span in spans
            if span.end <= end
        ),
    ).strip()
    return get_headline_cut_to_cap(
        marked_sentence, _get_match_word_index(text[start : spans[0].start].lstrip())
    )


def get_id_to_quoted_term_headline(
    rows: Iterable[tuple[int, str, str, str]],
    quoted_terms: tuple[SearchQueryTerm, ...],
) -> dict[int, str]:
    return {
        row_id: get_quoted_term_headline(
            text, fragment_headline, unquoted_words_marked_text, quoted_terms
        )
        for row_id, text, fragment_headline, unquoted_words_marked_text in rows
    }
