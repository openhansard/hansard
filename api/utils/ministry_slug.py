import re

_APOSTROPHES = ("'", "’")
_NON_LETTER_RUN = re.compile(r"[^a-z]+")
_SLUG_SEPARATOR = "-"
_NO_TEXT = ""


def get_ministry_slug(name: str) -> str:
    lowered_name = name.lower()
    for apostrophe in _APOSTROPHES:
        lowered_name = lowered_name.replace(apostrophe, _NO_TEXT)
    return _NON_LETTER_RUN.sub(_SLUG_SEPARATOR, lowered_name).strip(_SLUG_SEPARATOR)
