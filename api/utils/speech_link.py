import re
from datetime import date
from typing import Optional

from enums import ReportType, SpeechKind
from utils.markdown_text import strip_markdown

_ANCHOR_WORD = re.compile(r"[^\W_]+")
_ANCHOR_WORD_COUNT = 8
_ANCHOR_SEPARATOR = " "
_ASTERISK = "*"
_NO_TEXT = ""
_ANCHOR_PREFIX_LENGTH = 96
_ANCHOR_PREFIX_MARKUP = re.compile(r"[\[*_]")
_VERNACULAR_SPEECH_NOTE = re.compile(r"_?\[_?Please refer to Vernacular Speech_?\._?\]")
_FIRST_SITTING_YEAR_OF_UNCOUNTED_HEADINGS = 2013


# NOTE: an anchor leaves out the asterisk of A*STAR, because links shared before strip_markdown kept it hold "astar"
def _get_anchor_by_stripping_markdown(text: str) -> str:
    words = _ANCHOR_WORD.findall(
        strip_markdown(text).replace(_ASTERISK, _NO_TEXT).lower()
    )
    return _ANCHOR_SEPARATOR.join(words[:_ANCHOR_WORD_COUNT])


def get_speech_anchor(text: str) -> str:
    prefix = text[:_ANCHOR_PREFIX_LENGTH]
    # NOTE: strip_markdown changes the words of an ASCII prefix only through "[", "*" and "_", so a plain prefix skips it; a new markup rule in utils/markdown_text.py has to be reflected here. Non-ASCII text takes the full path because lowercasing it can depend on its neighbours (final sigma)
    if not prefix.isascii() or _ANCHOR_PREFIX_MARKUP.search(prefix) is not None:
        return _get_anchor_by_stripping_markdown(text)
    prefix_words = _ANCHOR_WORD.findall(prefix.lower())
    is_prefix_whole_text = len(prefix) == len(text)
    # NOTE: the eighth word is final only once a ninth follows it in the prefix, because text past the prefix can join the last word
    if len(prefix_words) <= _ANCHOR_WORD_COUNT and not is_prefix_whole_text:
        return _get_anchor_by_stripping_markdown(text)
    return _ANCHOR_SEPARATOR.join(prefix_words[:_ANCHOR_WORD_COUNT])


def _is_starting_with_anchor(anchor: Optional[str], speech_anchor: str) -> bool:
    if anchor is None:
        return False
    return anchor == speech_anchor or anchor.startswith(
        f"{speech_anchor}{_ANCHOR_SEPARATOR}"
    )


def get_ordinal_to_anchor_after_note(
    ordinal_to_transcript: dict[int, str],
) -> dict[int, str]:
    return {
        ordinal: get_speech_anchor(_VERNACULAR_SPEECH_NOTE.sub("", transcript, count=1))
        for ordinal, transcript in ordinal_to_transcript.items()
        if _VERNACULAR_SPEECH_NOTE.match(transcript) is not None
    }


# NOTE: a link shared before the Budget subject headings were stored counts paragraphs without them, and a later one counts with them, so a match close to either place is near
def get_uncounted_heading_ordinals(
    report_type: str,
    sitting_date: date,
    ordinal_to_kind: dict[int, Optional[SpeechKind]],
) -> frozenset[int]:
    if report_type != ReportType.BUDGET:
        return frozenset()
    if sitting_date.year < _FIRST_SITTING_YEAR_OF_UNCOUNTED_HEADINGS:
        return frozenset()
    return frozenset(
        ordinal
        for ordinal, kind in ordinal_to_kind.items()
        if kind == SpeechKind.HEADING
    )


def _get_ordinal_counting_without_headings(
    uncounted_heading_ordinals: frozenset[int], speech_ordinal: int
) -> int:
    counted_ordinal = speech_ordinal
    for heading_ordinal in sorted(uncounted_heading_ordinals):
        if heading_ordinal <= counted_ordinal:
            counted_ordinal += 1
    return counted_ordinal


def _get_nearest_linked_ordinal(
    ordinal_to_anchor: dict[int, str],
    speech_ordinal: int,
    counted_ordinal: int,
    speech_anchor: str,
) -> Optional[int]:
    if _is_starting_with_anchor(ordinal_to_anchor.get(speech_ordinal), speech_anchor):
        return speech_ordinal
    matching_ordinals = sorted(
        ordinal
        for ordinal, anchor in ordinal_to_anchor.items()
        if _is_starting_with_anchor(anchor, speech_anchor)
    )
    if not matching_ordinals:
        return None
    return min(
        matching_ordinals,
        key=lambda ordinal: min(
            abs(ordinal - speech_ordinal), abs(ordinal - counted_ordinal)
        ),
    )


def get_linked_speech_ordinal(
    ordinal_to_anchor: dict[int, str],
    ordinal_to_anchor_after_note: dict[int, str],
    uncounted_heading_ordinals: frozenset[int],
    speech_ordinal: int,
    speech_anchor: str,
) -> Optional[int]:
    counted_ordinal = _get_ordinal_counting_without_headings(
        uncounted_heading_ordinals, speech_ordinal
    )
    linked_ordinal = _get_nearest_linked_ordinal(
        ordinal_to_anchor, speech_ordinal, counted_ordinal, speech_anchor
    )
    if linked_ordinal is not None:
        return linked_ordinal
    # NOTE: Parliament sometimes adds "[Please refer to Vernacular Speech.]" to the start of a paragraph after a link to it was shared. The note is skipped only once the anchors with the note match nowhere, so a link made with the note keeps its paragraph
    return _get_nearest_linked_ordinal(
        ordinal_to_anchor_after_note, speech_ordinal, counted_ordinal, speech_anchor
    )
