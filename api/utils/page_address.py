from urllib.parse import quote, urlencode

from utils.site_address import NO_SAFE_CHARACTERS, REPORT_PATH_PREFIX

_NO_ANCHOR = ""
_SPEECH_ORDINAL_PARAMETER = "s"
_SPEECH_ANCHOR_PARAMETER = "q"


def get_report_path(report_slug: str) -> str:
    return f"{REPORT_PATH_PREFIX}{quote(report_slug, safe=NO_SAFE_CHARACTERS)}"


def get_speech_path(report_slug: str, ordinal: int, anchor: str) -> str:
    report_path = get_report_path(report_slug)
    if anchor == _NO_ANCHOR:
        return f"{report_path}#s{ordinal}"
    query = urlencode(
        {_SPEECH_ORDINAL_PARAMETER: ordinal, _SPEECH_ANCHOR_PARAMETER: anchor}
    )
    return f"{report_path}?{query}"
