from datetime import date
from unittest.mock import MagicMock

import pytest
from sqlmodel import Session

from enums import ReportType
from middleware import ministry_page as ministry_page_middleware
from middleware import page_text
from middleware.ministry_page import (
    MinistryPage,
    MinistryPageKind,
    MinistryPageReading,
)
from schemas.office import (
    GetMinistryReportsResponse,
    GetMinistryResponse,
    MinistryReportData,
)
from services import ministry_report as ministry_report_service
from services import office as office_service

_MINISTRY_ID = 1
_SEARCH_LINK_HTML = (
    '<a href="/search?ministry=health">Search questions to this ministry</a>'
)


def _get_ministry_response(is_ministry_with_questions: bool) -> GetMinistryResponse:
    return GetMinistryResponse(
        slug="health",
        name="Health",
        is_former=False,
        names=[],
        see_also=[],
        holders=[],
        is_ministry_with_questions=is_ministry_with_questions,
        budget_heads=[],
    )


def test_a_ministry_page_text_links_to_the_questions_put_to_it() -> None:
    reports = [_get_report_data("water-1", "Water", date(2026, 11, 3), 15)]

    ministry_html = page_text._get_ministry_html(_get_ministry_response(True), reports)

    assert f"<h2>Questions</h2>\n<p>{_SEARCH_LINK_HTML}</p>\n<p>1 question</p>" in (
        ministry_html
    )


def test_a_ministry_page_text_with_no_questions_has_no_search_link() -> None:
    ministry_html = page_text._get_ministry_html(_get_ministry_response(False), [])

    assert "/search" not in ministry_html


@pytest.mark.parametrize(
    ("kind", "ministry_ids_with_questions", "is_expected_with_questions"),
    [
        (MinistryPageKind.MINISTRY, {_MINISTRY_ID}, True),
        (MinistryPageKind.MINISTRY, set(), False),
        (MinistryPageKind.PORTFOLIO, {_MINISTRY_ID}, False),
        (MinistryPageKind.OFFICE, {_MINISTRY_ID}, False),
    ],
)
def test_only_a_ministry_page_with_a_question_put_to_it_has_questions(
    monkeypatch: pytest.MonkeyPatch,
    kind: MinistryPageKind,
    ministry_ids_with_questions: set[int],
    is_expected_with_questions: bool,
) -> None:
    def get_one_ministry_id(
        ministry_page_reading: MinistryPageReading, ministry_page: MinistryPage
    ) -> list[int]:
        return [_MINISTRY_ID]

    monkeypatch.setattr(
        ministry_page_middleware, "get_ministry_page_ministry_ids", get_one_ministry_id
    )
    ministry_page = MinistryPage(slug="health", name="Health", kind=kind, parts=[])
    ministry_page_reading = MinistryPageReading(
        ministry_pages=[ministry_page],
        latest_sitting_date=date(2026, 11, 3),
        ministry_id_to_ministry={},
        ministry_see_alsos=[],
        printed_range_id_and_lane_name_to_page_slug={},
    )

    assert (
        ministry_page_middleware.is_ministry_page_with_questions(
            ministry_page, ministry_page_reading, ministry_ids_with_questions
        )
        is is_expected_with_questions
    )


def _get_report_data(
    slug: str, title: str, sitting_date: date, parliament_number: int
) -> MinistryReportData:
    return MinistryReportData(
        report_slug=slug,
        title=title,
        subtitle="",
        report_type=ReportType.ORAL_ANSWER,
        sitting_date=sitting_date,
        parliament_number=parliament_number,
        paragraph_count=1,
        division_count=0,
        is_text_available=True,
    )


def test_a_ministry_page_text_prints_its_questions_by_parliament() -> None:
    reports = [
        _get_report_data("water-2", "Water & <Drains>", date(2026, 11, 4), 15),
        _get_report_data("water-1", "Water", date(2026, 11, 3), 15),
        _get_report_data("ports-1", "Ports", date(2020, 6, 1), 13),
    ]

    ministry_html = page_text._get_ministry_html(_get_ministry_response(True), reports)

    assert ministry_html.endswith(
        "\n".join(
            [
                "<h2>Questions</h2>",
                f"<p>{_SEARCH_LINK_HTML}</p>",
                "<p>3 questions</p>",
                "<h3>Parliament 15</h3>",
                "<ol>",
                '<li><a href="/reports/water-2">Water &amp; &lt;Drains&gt;</a>, 4 November 2026, Oral answer</li>',
                '<li><a href="/reports/water-1">Water</a>, 3 November 2026, Oral answer</li>',
                "</ol>",
                "<h3>Parliament 13</h3>",
                "<ol>",
                '<li><a href="/reports/ports-1">Ports</a>, 1 June 2020, Oral answer</li>',
                "</ol>",
                "</main>",
            ]
        )
    )


def test_a_ministry_page_text_counts_one_question_in_the_singular() -> None:
    reports = [_get_report_data("water-1", "Water", date(2026, 11, 3), 15)]

    ministry_html = page_text._get_ministry_html(_get_ministry_response(True), reports)

    assert "<p>1 question</p>" in ministry_html


def test_a_ministry_page_text_with_no_questions_has_no_questions_section() -> None:
    ministry_html = page_text._get_ministry_html(_get_ministry_response(False), [])

    assert "<h2>Questions</h2>" not in ministry_html


@pytest.mark.parametrize(
    ("is_ministry_with_questions", "is_list_read"), [(True, True), (False, False)]
)
def test_the_list_is_read_only_for_a_ministry_with_questions(
    monkeypatch: pytest.MonkeyPatch,
    is_ministry_with_questions: bool,
    is_list_read: bool,
) -> None:
    list_reads: list[str] = []

    def get_reports(
        ministry_slug: str, page: int, page_size: int, session: Session
    ) -> GetMinistryReportsResponse:
        list_reads.append(ministry_slug)
        return GetMinistryReportsResponse(
            reports=[_get_report_data("water-1", "Water", date(2026, 11, 3), 15)],
            page=page,
            page_size=page_size,
            has_next_page=False,
            total_count=1,
        )

    monkeypatch.setattr(
        office_service,
        "get_ministry",
        lambda ministry_slug, session: _get_ministry_response(
            is_ministry_with_questions
        ),
    )
    monkeypatch.setattr(ministry_report_service, "get_ministry_reports", get_reports)
    monkeypatch.setattr(page_text, "engine", MagicMock())
    monkeypatch.setattr(page_text, "Session", MagicMock())

    ministry_html = page_text._get_ministry_page_text_html("health")

    assert (list_reads == ["health"]) is is_list_read
    assert ("<h2>Questions</h2>" in ministry_html) is is_list_read
