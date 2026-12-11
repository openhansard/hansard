from datetime import date

import pytest

from middleware import page_text
from middleware.ministry_page import (
    MinistryPage,
    MinistryPageKind,
    MinistryPageReading,
)
from schemas.office import GetMinistryResponse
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
    )


def test_a_ministry_page_text_links_to_the_questions_put_to_it() -> None:
    ministry_html = page_text._get_ministry_html(_get_ministry_response(True))

    assert _SEARCH_LINK_HTML in ministry_html


def test_a_ministry_page_text_with_no_questions_has_no_search_link() -> None:
    ministry_html = page_text._get_ministry_html(_get_ministry_response(False))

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
        office_service, "get_ministry_page_ministry_ids", get_one_ministry_id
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
        office_service._is_ministry_page_with_questions(
            ministry_page, ministry_page_reading, ministry_ids_with_questions
        )
        is is_expected_with_questions
    )
