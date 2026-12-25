from typing import Optional

_NO_COLUMNS = ""
_COLUMN_RANGE_SEPARATOR = "\u2013"


def get_column_citation(column_start: Optional[int], column_end: Optional[int]) -> str:
    if column_start is None or column_end is None:
        return _NO_COLUMNS
    if column_start == column_end:
        return f" at col {column_start}"
    return f" at cols {column_start}{_COLUMN_RANGE_SEPARATOR}{column_end}"
