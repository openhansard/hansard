import re

from enums import ReportType

DEBATE_REPORT_TYPES = (
    ReportType.MOTION,
    ReportType.MINISTERIAL_STATEMENT,
    ReportType.PRESIDENT_ADDRESS,
    ReportType.BUDGET,
)

_APPENDIX_PREFIX_PATTERN = re.compile(
    r"^\s*append(?:ix|ices|ixes)\b(?:\s+to\b)?[\s\-–—:]*", re.IGNORECASE
)
_NON_WORD_PATTERN = re.compile(r"[\W_]+")
_SMALL_WORD_PATTERN = re.compile(r"\b(?:the|of)\b")
_BUDGET_STATEMENT_TITLE_KEY = "annual budget statement"
_BUDGET_STATEMENT_DEBATE_TITLE_KEY = "debate on annual budget statement"


def get_debate_title_key(title: str) -> str:
    words = _NON_WORD_PATTERN.sub(
        " ", _APPENDIX_PREFIX_PATTERN.sub("", title).casefold()
    )
    title_key = " ".join(_SMALL_WORD_PATTERN.sub(" ", words).split())
    if title_key == _BUDGET_STATEMENT_DEBATE_TITLE_KEY:
        return _BUDGET_STATEMENT_TITLE_KEY
    return title_key


def is_debate_report(report_type: str, title: str) -> bool:
    if report_type == ReportType.BUDGET:
        return get_debate_title_key(title) == _BUDGET_STATEMENT_TITLE_KEY
    return (
        report_type == ReportType.MOTION
        or report_type == ReportType.MINISTERIAL_STATEMENT
        or report_type == ReportType.PRESIDENT_ADDRESS
    )
