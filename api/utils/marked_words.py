import re
from dataclasses import dataclass
from functools import reduce
from itertools import accumulate

from utils.search_query import SearchQueryTerm, get_python_exact_form_pattern

_MARKED_WORD = re.compile(r"<mark>(.+?)</mark>")
_MARK_TAG = re.compile(r"</?mark>")
_MARK_START = "<mark>"
_MARK_END = "</mark>"


@dataclass(frozen=True)
class MarkSpan:
    start: int
    end: int


def get_marked_words(marked_texts: list[str]) -> list[str]:
    return sorted(
        {
            word.lower()
            for marked_text in marked_texts
            for word in _MARKED_WORD.findall(marked_text)
        }
    )


def get_text_without_marks(marked_text: str) -> str:
    return _MARK_TAG.sub("", marked_text)


def _get_spans_with(
    merged_spans: tuple[MarkSpan, ...], span: MarkSpan
) -> tuple[MarkSpan, ...]:
    if merged_spans == () or span.start >= merged_spans[-1].end:
        return (*merged_spans, span)
    return (
        *merged_spans[:-1],
        MarkSpan(merged_spans[-1].start, max(merged_spans[-1].end, span.end)),
    )


def _get_merged_spans(spans: list[MarkSpan]) -> tuple[MarkSpan, ...]:
    return reduce(
        _get_spans_with,
        sorted(spans, key=lambda span: (span.start, span.end)),
        (),
    )


def _get_quoted_term_spans(
    text: str, quoted_terms: tuple[SearchQueryTerm, ...]
) -> list[MarkSpan]:
    return [
        MarkSpan(match.start(), match.end())
        for term in quoted_terms
        for match in get_python_exact_form_pattern(term.words).finditer(text)
    ]


def _get_marked_word_spans(text: str, marked_text: str) -> list[MarkSpan]:
    # NOTE: positions hold only while the marks are the one difference from the text
    if get_text_without_marks(marked_text) != text:
        return []
    tags = list(_MARK_TAG.finditer(marked_text))
    tag_lengths_before = accumulate((len(tag.group(0)) for tag in tags), initial=0)
    positions = [
        tag.start() - length_before
        for tag, length_before in zip(tags, tag_lengths_before)
    ]
    return [MarkSpan(start, end) for start, end in zip(positions[::2], positions[1::2])]


def get_mark_spans(
    text: str, marked_text: str, quoted_terms: tuple[SearchQueryTerm, ...]
) -> tuple[MarkSpan, ...]:
    return _get_merged_spans(
        [
            *_get_quoted_term_spans(text, quoted_terms),
            *_get_marked_word_spans(text, marked_text),
        ]
    )


def get_text_with_marks(text: str, spans: tuple[MarkSpan, ...]) -> str:
    starts = [0, *(span.end for span in spans)]
    return (
        "".join(
            text[start : span.start]
            + _MARK_START
            + text[span.start : span.end]
            + _MARK_END
            for start, span in zip(starts, spans)
        )
        + text[starts[-1] :]
    )


# NOTE: overlapping terms come back joined, as "fair price shop" for "fair price" "price shop", because a reader of these texts marks one at a time
def get_quoted_texts(
    texts: list[str], quoted_terms: tuple[SearchQueryTerm, ...]
) -> list[str]:
    return sorted(
        {
            text[span.start : span.end]
            for text in texts
            for span in _get_merged_spans(_get_quoted_term_spans(text, quoted_terms))
        }
    )
