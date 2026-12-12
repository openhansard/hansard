import re

from utils.markdown_text import strip_markdown

_MAX_SNIPPET_WORDS = 35
_MAX_QUOTE_LENGTH = 200
_SENTENCE_END = re.compile(r"[.?!](?=\s|$)")
_FULL_STOP = "."
_ABBREVIATION_BEFORE_FULL_STOP = re.compile(r"\b(?:[A-Z]|[Hh]on)$")
_NUMBER_ABBREVIATION_BEFORE_FULL_STOP = re.compile(r"\b(?:No|Nos|Cap)$")
_NUMBER_AFTER_SPACE = re.compile(r"\s+\d")
_WORD_SEPARATOR = " "
_SPEAKER_LABEL_SEPARATOR = ": "
_ASKED_WORD = "asked"
_ELLIPSIS = "…"


def get_transcript_snippet(transcript: str) -> str:
    words = transcript.split()
    if len(words) <= _MAX_SNIPPET_WORDS:
        return _WORD_SEPARATOR.join(words)
    return _WORD_SEPARATOR.join(words[:_MAX_SNIPPET_WORDS]) + _ELLIPSIS


# NOTE: the record puts a full stop inside a sentence after an initial ("Mr E. W. Barker"), after "hon." and before a number ("No. 32", "Cap. 89"), so a quote cut there stops mid-name or mid-citation; "No." with no number after it still ends a sentence
def _is_sentence_end(plain: str, mark_index: int) -> bool:
    if plain[mark_index] != _FULL_STOP:
        return True
    text_before_mark = plain[:mark_index]
    if _ABBREVIATION_BEFORE_FULL_STOP.search(text_before_mark) is not None:
        return False
    if _NUMBER_ABBREVIATION_BEFORE_FULL_STOP.search(text_before_mark) is None:
        return True
    return _NUMBER_AFTER_SPACE.match(plain, mark_index + 1) is None


def get_transcript_quote(transcript: str) -> str:
    plain = strip_markdown(transcript)
    if len(plain) <= _MAX_QUOTE_LENGTH:
        return plain
    sentence_ends = [
        match.end()
        for match in _SENTENCE_END.finditer(plain)
        if match.end() <= _MAX_QUOTE_LENGTH and _is_sentence_end(plain, match.start())
    ]
    if sentence_ends:
        return plain[: sentence_ends[-1]]
    whole_word_text = plain[: _MAX_QUOTE_LENGTH - 1].rsplit(_WORD_SEPARATOR, 1)[0]
    return whole_word_text + _ELLIPSIS


def get_paragraph_quote(speaker_label: str, transcript: str) -> str:
    quote = get_transcript_quote(transcript)
    # NOTE: the record prints a question as one sentence with the asker as its subject, so that label takes no colon
    if quote.startswith(_ASKED_WORD):
        return f"{speaker_label}{_WORD_SEPARATOR}{quote}"
    return f"{speaker_label}{_SPEAKER_LABEL_SEPARATOR}{quote}"
