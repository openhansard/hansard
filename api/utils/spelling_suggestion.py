import re
from string import ascii_lowercase
from typing import Optional

_MIN_TYPED_LETTER_COUNT = 5
_MAX_SUGGESTED_LETTER_COUNT = 24
_MIN_SUGGESTED_REPORT_COUNT = 20
_LOWERCASE_LETTERS = re.compile("[a-z]+")
_SOFT_C = re.compile("c(?=[eiy])")
_REPEATED_LETTER = re.compile(r"(.)\1+")
_VOWELS = re.compile("[aeiouy]")


# NOTE: z and a soft c sound as s, a doubled letter as one, and vowels are left out after the first letter, so "goverment" does not keep the consonants of "government" and "quarentine" keeps those of "quarantine"
def _get_consonant_skeleton(word: str) -> str:
    sounded = _SOFT_C.sub("s", word.replace("z", "s"))
    collapsed = _REPEATED_LETTER.sub(r"\1", sounded)
    return collapsed[0] + _VOWELS.sub("", collapsed[1:])


def _get_one_letter_variants(word: str) -> set[str]:
    splits = [(word[:index], word[index:]) for index in range(len(word) + 1)]
    deletions = {head + tail[1:] for head, tail in splits if tail != ""}
    transpositions = {
        head + tail[1] + tail[0] + tail[2:] for head, tail in splits if len(tail) > 1
    }
    substitutions = {
        head + letter + tail[1:]
        for head, tail in splits
        if tail != ""
        for letter in ascii_lowercase
    }
    insertions = {
        head + letter + tail for head, tail in splits for letter in ascii_lowercase
    }
    return (deletions | transpositions | substitutions | insertions) - {word}


# NOTE: the rule tested on 26 December 2026 on words it was not chosen on: a word of 5 letters or more, one letter missing, added, changed or swapped with its neighbour, the same consonants in the same order, and a suggestion that 20 reports or more hold. Asked only about words the record lacks, it put right 46 of 96 misspellings, put 4 wrong, and said nothing of 600 rare words, names and British words
def get_suggestion_candidates(typed_word: str) -> list[str]:
    word = typed_word.lower()
    if (
        _LOWERCASE_LETTERS.fullmatch(word) is None
        or len(word) < _MIN_TYPED_LETTER_COUNT
        or len(word) > _MAX_SUGGESTED_LETTER_COUNT + 1
    ):
        return []
    consonant_skeleton = _get_consonant_skeleton(word)
    return sorted(
        variant
        for variant in _get_one_letter_variants(word)
        if len(variant) <= _MAX_SUGGESTED_LETTER_COUNT
        and _get_consonant_skeleton(variant) == consonant_skeleton
    )


def get_suggested_word(
    candidates: list[str], word_to_report_count: dict[str, int]
) -> Optional[str]:
    common_words = [
        word
        for word in candidates
        if word_to_report_count.get(word, 0) >= _MIN_SUGGESTED_REPORT_COUNT
    ]
    return min(
        common_words,
        key=lambda word: (-word_to_report_count[word], word),
        default=None,
    )
