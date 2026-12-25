from datetime import datetime
from typing import Optional

import pytest

from database.report import Report
from enums import ReportType
from services import preview as preview_service


def _get_report(column_start: Optional[int], column_end: Optional[int]) -> Report:
    return Report(
        id=1,
        volume_number=86,
        parliament_number=11,
        sitting_date=datetime(2009, 5, 29),
        speech_number=1,
        title="A REPORT",
        report_id="report#",
        report_type=ReportType.ORAL_ANSWER,
        report_version="1",
        column_start=column_start,
        column_end=column_end,
    )


@pytest.mark.parametrize(
    ("column_start", "column_end", "columns"),
    [(22, 78, " at cols 22\u201378"), (61, 61, " at col 61"), (None, None, "")],
)
def test_a_report_preview_cites_its_column_range(
    column_start: Optional[int], column_end: Optional[int], columns: str
) -> None:
    sentence = preview_service._get_citation_sentence(
        _get_report(column_start, column_end), "29 May 2009"
    )

    assert sentence == (
        "Singapore Parliamentary Debates, Official Report (29 May 2009) "
        f"vol 86{columns}."
    )
