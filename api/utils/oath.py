import re
from dataclasses import dataclass
from typing import Optional

_PROCEDURAL_LINE = re.compile(r"^\[\(proc text\) (?P<content>.+) \(proc text\)\]$")
_HEADING_MARK = "_"
_LANGUAGE_NOTE = re.compile(r"\(in [^)]*\)", re.IGNORECASE)
_PLACE_HEADING = re.compile(
    r"^(?:at\s+|group\s+\d+\s+[–-]\s+(?:at\s+)?)(?P<place>.+)$", re.IGNORECASE
)
_OATH_LINE = re.compile(r"^(?P<name>.+) \((?P<constituency>[^()]+)\)$")
_TITLE_WORDS = frozenset({"mr", "mrs", "ms", "miss", "dr", "assoc", "prof", "er"})


@dataclass(frozen=True)
class Oath:
    place: str
    name: str
    constituency: str


def _get_heading_place(heading: str) -> Optional[str]:
    text = " ".join(_LANGUAGE_NOTE.sub("", heading.replace(_HEADING_MARK, "")).split())
    place_heading = _PLACE_HEADING.match(text)
    if place_heading is None:
        return None
    return place_heading.group("place")


def _get_name_words(name: str) -> set[str]:
    return set(name.casefold().replace(".", "").split()) - _TITLE_WORDS


def get_oaths(markdown_content: str) -> list[Oath]:
    oaths: list[Oath] = []
    place: Optional[str] = None
    for line in markdown_content.splitlines():
        procedural_line = _PROCEDURAL_LINE.match(line)
        if procedural_line is None:
            continue
        content = procedural_line.group("content").strip()
        if content.startswith(_HEADING_MARK) and content.endswith(_HEADING_MARK):
            place = _get_heading_place(content)
            continue
        oath_line = _OATH_LINE.match(content)
        if place is not None and oath_line is not None:
            oaths.append(
                Oath(
                    place=place,
                    name=oath_line.group("name"),
                    constituency=oath_line.group("constituency"),
                )
            )
    return oaths


def is_oath_of_attendance(
    oath: Oath, attendance_name: str, attendance_constituency: str
) -> bool:
    if not attendance_constituency.casefold().startswith(oath.constituency.casefold()):
        return False
    oath_words = _get_name_words(oath.name)
    attendance_words = _get_name_words(attendance_name)
    return (
        bool(oath_words)
        and bool(attendance_words)
        and (oath_words <= attendance_words or attendance_words <= oath_words)
    )
