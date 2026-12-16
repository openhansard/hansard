import re

_MAX_EMPHASIS_LENGTH = 300
_HEADING_HASHES = re.compile(r"^[ \t]*#{1,6}(?=\s|$)", re.MULTILINE)
_BLOCKQUOTE_MARKER = re.compile(r"^[ \t]*>+[ \t]?", re.MULTILINE)
_BULLET_MARKER = re.compile(r"^[ \t]*[-*+][ \t]+", re.MULTILINE)
_LINK = re.compile(r"!?\[([^\]]*)\]\([^)\s]*\)")
_UNDERSCORE_EMPHASIS = re.compile(
    rf"(?<!\w)(_{{1,3}})(?=\S)(.{{1,{_MAX_EMPHASIS_LENGTH}}}?)(?<=\S)\1(?!\w)",
    re.DOTALL,
)
# NOTE: one asterisk between two letters or digits is printed, as in A*STAR
_STRAY_ASTERISKS = re.compile(r"\*{2,}|(?<!\w)(?<!\w</mark>)\*|\*(?!(?:</?mark>)?\w)")


def strip_markdown(text: str) -> str:
    plain = _BLOCKQUOTE_MARKER.sub("", text)
    plain = _BULLET_MARKER.sub("", plain)
    plain = _HEADING_HASHES.sub("", plain)
    plain = _LINK.sub(r"\1", plain)
    plain = _UNDERSCORE_EMPHASIS.sub(r"\2", plain)
    plain = _STRAY_ASTERISKS.sub("", plain)
    return " ".join(plain.split())
