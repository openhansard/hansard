from typing import Optional

_NO_SUBTITLE = ""
_HEADING_SEPARATOR = " "


def get_whitespace_collapsed_title(title: str) -> str:
    return " ".join(title.split())


# NOTE: many subtitles are the title's own last words split off, such as "(No 111)" or "(SMEs)", so the heading is the two as stored, one after the other, and drops no words a subtitle repeats
def get_report_heading(title: str, subtitle: Optional[str]) -> str:
    if subtitle is None or subtitle == _NO_SUBTITLE:
        return title
    return f"{title}{_HEADING_SEPARATOR}{subtitle}"
