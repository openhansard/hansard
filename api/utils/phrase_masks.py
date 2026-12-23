import hashlib
from dataclasses import dataclass

_MASK_BIT_COUNT = 128
_HALF_BIT_COUNT = 64
_MIN_PHRASE_WORD_COUNT = 2
_MAX_NEIGHBOUR_WORD_COUNT = 2
_UNSIGNED_HALF_LIMIT = 1 << _HALF_BIT_COUNT
_SIGN_BIT = 1 << (_HALF_BIT_COUNT - 1)


@dataclass(frozen=True)
class PhraseWordMask:
    word: str
    left_low: int
    left_high: int
    right_low: int
    right_high: int


# NOTE: two bits of 128 from the first two bytes of the md5 of the words joined by one space, as the scraper builds report_search_word_mask (hansard-scraper utils/phrase_masks.py); a change to either is a change to both, and tests/test_phrase_masks.py holds values the scraper's tests repeat
def _get_gram_mask(gram: str) -> int:
    digest = hashlib.md5(gram.encode(), usedforsecurity=False).digest()
    return (1 << (digest[0] % _MASK_BIT_COUNT)) | (1 << (digest[1] % _MASK_BIT_COUNT))


def _get_signed_half(mask: int, shift: int) -> int:
    half = (mask >> shift) % _UNSIGNED_HALF_LIMIT
    if half >= _SIGN_BIT:
        return half - _UNSIGNED_HALF_LIMIT
    return half


# NOTE: only plain ASCII letters and digits, because the scraper splits text at every character that is not one and the phrase check reads a word the same way; a word with an apostrophe, a hyphen or a letter outside ASCII keeps the path it had
def is_phrase_masked(words: tuple[str, ...]) -> bool:
    return len(words) >= _MIN_PHRASE_WORD_COUNT and all(
        word.isascii() and word.isalnum() for word in words
    )


# NOTE: the words that come before and after a word in the phrase, up to two each side, give the bits its report's mask must hold for that word; the first word has nothing before it and the last nothing after
def get_phrase_word_masks(words: tuple[str, ...]) -> list[PhraseWordMask]:
    lowercase_words = [word.lower() for word in words]
    phrase_word_masks = []
    for position, word in enumerate(lowercase_words):
        left = 0
        right = 0
        for neighbour_count in range(1, _MAX_NEIGHBOUR_WORD_COUNT + 1):
            if position >= neighbour_count:
                left |= _get_gram_mask(
                    " ".join(lowercase_words[position - neighbour_count : position + 1])
                )
            if position + neighbour_count < len(lowercase_words):
                right |= _get_gram_mask(
                    " ".join(lowercase_words[position : position + neighbour_count + 1])
                )
        phrase_word_masks.append(
            PhraseWordMask(
                word,
                _get_signed_half(left, 0),
                _get_signed_half(left, _HALF_BIT_COUNT),
                _get_signed_half(right, 0),
                _get_signed_half(right, _HALF_BIT_COUNT),
            )
        )
    return phrase_word_masks
