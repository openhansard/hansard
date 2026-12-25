from contextlib import nullcontext
from datetime import datetime
from typing import Optional
from unittest.mock import MagicMock

import pytest

from database.report import Report
from database.speech import Speech
from enums import ReportType, SearchSort
from services import search as search_service


def _get_report(subtitle: Optional[str]) -> Report:
    return Report(
        id=1,
        volume_number=1,
        parliament_number=14,
        sitting_date=datetime(2026, 3, 4),
        speech_number=1,
        title="Committee of Supply",
        subtitle=subtitle,
        report_id="report#",
        report_type=ReportType.BUDGET,
        report_version="1",
    )


def _get_speech() -> Speech:
    return Speech(
        id=1,
        report_id=1,
        ordinal=1,
        transcript="Flats.",
        sitting_date=datetime(2026, 3, 4),
        report_type=ReportType.BUDGET,
    )


@pytest.mark.parametrize(
    ("stored", "served"),
    [("(Ministry of Law)", "(Ministry of Law)"), (None, "")],
)
def test_a_speech_match_carries_its_reports_printed_subtitle(
    stored: Optional[str], served: str
) -> None:
    match = search_service._get_speech_match_data(
        _get_speech(), _get_report(stored), None, "Flats.", 1, [], 0, ""
    )

    assert match.subtitle == served


@pytest.mark.parametrize(
    ("stored", "served"),
    [("(Ministry of Law)", "(Ministry of Law)"), (None, "")],
)
def test_a_report_match_carries_its_printed_subtitle(
    stored: Optional[str], served: str
) -> None:
    match = search_service._get_report_words_match(
        _get_report(stored), None, "", {}, True, 0, "", []
    )

    assert match.subtitle == served


def test_a_report_title_search_carries_each_printed_subtitle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    report = _get_report("(Ministry of Law)")
    monkeypatch.setattr(
        search_service, "hold_search_slot", lambda endpoint: nullcontext()
    )
    monkeypatch.setattr(search_service, "get_taken_down_report_ids", lambda session: [])
    monkeypatch.setattr(search_service, "_get_reports", lambda *arguments: [report])
    crud_division = MagicMock()
    crud_division.return_value.get_sprs_report_id_to_count_by_sprs_report_ids.return_value = {}
    monkeypatch.setattr(search_service, "CRUDReport", MagicMock())
    monkeypatch.setattr(search_service, "CRUDDivision", crud_division)
    monkeypatch.setattr(
        search_service,
        "get_report_id_to_link_lines",
        lambda reports, session: {report.report_id: []},
    )

    response = search_service.search_reports(
        "",
        None,
        None,
        None,
        None,
        None,
        None,
        SearchSort.DATE,
        1,
        20,
        MagicMock(),
    )

    assert [result.subtitle for result in response.results] == ["(Ministry of Law)"]
