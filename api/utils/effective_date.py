from datetime import date

_YEAR_TEXT_LENGTH = 4
_MONTH_TEXT_LENGTH = 7
_FIRST_MONTH = 1
_FIRST_DAY = 1
_DATE_PART_SEPARATOR = "-"


def get_effective_date(effective_date_printed: str) -> date:
    if len(effective_date_printed) == _YEAR_TEXT_LENGTH:
        return date(int(effective_date_printed), _FIRST_MONTH, _FIRST_DAY)
    if len(effective_date_printed) == _MONTH_TEXT_LENGTH:
        year_text, month_text = effective_date_printed.split(_DATE_PART_SEPARATOR)
        return date(int(year_text), int(month_text), _FIRST_DAY)
    return date.fromisoformat(effective_date_printed)
