from datetime import date, datetime, timedelta
from typing import Optional

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from database.ministry import Ministry
from database.report import Report
from enums import ReportType
from middleware.ministry_page import (
    MinistryPage,
    MinistryPageKind,
    MinistryPagePart,
    MinistryPageReading,
)
from services import ministry_report as ministry_report_service

_REPORTS_PATH = "/offices/ministries/health/reports"
_HEALTH_MINISTRY_ID = 1
_HEALTH_AND_WELFARE_MINISTRY_ID = 2
_COMMUNICATIONS_AND_WORKS_MINISTRY_ID = 3
_NO_QUESTIONS_MINISTRY_ID = 4
_TAKEN_DOWN_REPORT_ID = 3


def _get_report(report_row_id: int, title: str, subtitle: Optional[str]) -> Report:
    return Report(
        id=report_row_id,
        volume_number=1,
        parliament_number=15,
        sitting_date=datetime(2026, 11, 4) - timedelta(days=report_row_id),
        speech_number=1,
        title=title,
        subtitle=subtitle,
        report_id=f"report-{report_row_id}#",
        report_type=ReportType.ORAL_ANSWER,
        report_version="1",
    )


def _get_part(name: str) -> MinistryPagePart:
    return MinistryPagePart(
        name=name, start_date=None, end_date=None, renamed_to=None, lane_ranges=[]
    )


def _get_page(
    slug: str, name: str, kind: MinistryPageKind, part_names: list[str]
) -> MinistryPage:
    return MinistryPage(
        slug=slug,
        name=name,
        kind=kind,
        parts=[_get_part(part_name) for part_name in part_names],
    )


def _get_reading() -> MinistryPageReading:
    return MinistryPageReading(
        ministry_pages=[
            _get_page(
                "health",
                "Health",
                MinistryPageKind.MINISTRY,
                ["Health and Welfare", "Health"],
            ),
            _get_page(
                "communications-and-works",
                "Communications and Works",
                MinistryPageKind.MINISTRY,
                ["Communications and Works"],
            ),
            _get_page("law", "Law", MinistryPageKind.MINISTRY, ["Law"]),
            _get_page("speaker", "Speaker", MinistryPageKind.OFFICE, ["Speaker"]),
            _get_page(
                "coordinating-health",
                "Coordinating Health",
                MinistryPageKind.PORTFOLIO,
                ["Health"],
            ),
        ],
        latest_sitting_date=date(2026, 11, 3),
        ministry_id_to_ministry={
            _HEALTH_MINISTRY_ID: Ministry(id=_HEALTH_MINISTRY_ID, name="Health"),
            _HEALTH_AND_WELFARE_MINISTRY_ID: Ministry(
                id=_HEALTH_AND_WELFARE_MINISTRY_ID, name="Health and Welfare"
            ),
            _COMMUNICATIONS_AND_WORKS_MINISTRY_ID: Ministry(
                id=_COMMUNICATIONS_AND_WORKS_MINISTRY_ID,
                name="Communications and Works",
            ),
            _NO_QUESTIONS_MINISTRY_ID: Ministry(
                id=_NO_QUESTIONS_MINISTRY_ID, name="Law"
            ),
        },
        ministry_see_alsos=[],
        printed_range_id_and_lane_name_to_page_slug={},
    )


class _FakeReport:
    reports: list[Report] = []
    ministry_id_to_report_ids: dict[int, list[int]] = {}
    limits: list[int] = []

    def __init__(self, session: Session):
        self.session = session

    def get_all_ids_by_report_put_to_ministry_ids_excluding_report_ids(
        self, ministry_ids: list[int], excluded_report_ids: list[int]
    ) -> list[int]:
        return sorted(
            {
                report_id
                for ministry_id in ministry_ids
                for report_id in self.ministry_id_to_report_ids.get(ministry_id, [])
                if report_id not in excluded_report_ids
            }
        )

    def get_all_ids_by_ids(
        self, report_ids: list[int], limit: int, offset: int
    ) -> list[int]:
        self.limits.append(limit)
        newest_first = sorted(
            (report for report in self.reports if report.id in report_ids),
            key=lambda report: (-report.sitting_date.timestamp(), report.id),
        )
        return [report.id for report in newest_first][offset : offset + limit]

    def get_by_ids(self, report_ids: list[int]) -> list[Report]:
        return [report for report in reversed(self.reports) if report.id in report_ids]


class _FakeSpeech:
    def __init__(self, session: Session):
        self.session = session

    def get_report_id_to_speech_count_by_report_ids(
        self, report_ids: list[int]
    ) -> dict[int, int]:
        return {report_id: report_id for report_id in report_ids if report_id != 2}


class _FakeDivision:
    def __init__(self, session: Session):
        self.session = session

    def get_sprs_report_id_to_count_by_sprs_report_ids(
        self, sprs_report_ids: list[str]
    ) -> dict[Optional[str], int]:
        return {"report-1#": 2}


def _use_reports(
    monkeypatch: pytest.MonkeyPatch,
    reports: list[Report],
    health_report_ids: list[int],
) -> None:
    monkeypatch.setattr(_FakeReport, "reports", reports)
    monkeypatch.setattr(
        _FakeReport,
        "ministry_id_to_report_ids",
        {
            _HEALTH_MINISTRY_ID: health_report_ids,
            _HEALTH_AND_WELFARE_MINISTRY_ID: [],
            _COMMUNICATIONS_AND_WORKS_MINISTRY_ID: [1],
        },
    )


@pytest.fixture(autouse=True)
def fake_ministry_reports(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ministry_report_service, "CRUDReport", _FakeReport)
    monkeypatch.setattr(ministry_report_service, "CRUDSpeech", _FakeSpeech)
    monkeypatch.setattr(ministry_report_service, "CRUDDivision", _FakeDivision)
    monkeypatch.setattr(
        ministry_report_service,
        "get_ministry_page_reading",
        lambda session: _get_reading(),
    )
    monkeypatch.setattr(
        ministry_report_service,
        "get_taken_down_report_ids",
        lambda session: [_TAKEN_DOWN_REPORT_ID],
    )
    monkeypatch.setattr(_FakeReport, "limits", [])
    _use_reports(
        monkeypatch,
        [
            _get_report(1, "Ports & <Harbours>\n of  Singapore", "(Ministry of Law)"),
            _get_report(2, "Water", None),
            _get_report(_TAKEN_DOWN_REPORT_ID, "Taken down", None),
            _get_report(4, "Not put to Health", None),
        ],
        [1, 2, _TAKEN_DOWN_REPORT_ID],
    )


def test_the_list_holds_the_newest_reports_put_to_the_ministry_with_their_fields(
    api_client: TestClient,
) -> None:
    response = api_client.get(_REPORTS_PATH)

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["cache-control"] == "public, max-age=3600"
    assert response.json() == {
        "reports": [
            {
                "report_slug": "report-1",
                "title": "Ports & <Harbours>\n of  Singapore",
                "report_type": ReportType.ORAL_ANSWER,
                "sitting_date": "2026-11-03",
                "parliament_number": 15,
                "paragraph_count": 1,
                "division_count": 2,
                "is_text_available": True,
            },
            {
                "report_slug": "report-2",
                "title": "Water",
                "report_type": ReportType.ORAL_ANSWER,
                "sitting_date": "2026-11-02",
                "parliament_number": 15,
                "paragraph_count": 0,
                "division_count": 0,
                "is_text_available": False,
            },
        ],
        "page": 1,
        "page_size": 20,
        "has_next_page": False,
        "total_count": 2,
    }


def test_the_list_pages_with_an_exact_count(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _use_reports(
        monkeypatch,
        [_get_report(row_id, "Water", None) for row_id in range(1, 7)],
        [1, 2, 3, 4, 5, 6],
    )

    first_page = api_client.get(_REPORTS_PATH, params={"page_size": 2}).json()
    last_page = api_client.get(_REPORTS_PATH, params={"page": 3, "page_size": 2}).json()
    beyond_page = api_client.get(
        _REPORTS_PATH, params={"page": 4, "page_size": 2}
    ).json()

    assert [report["report_slug"] for report in first_page["reports"]] == [
        "report-1",
        "report-2",
    ]
    assert first_page["has_next_page"] is True
    assert last_page["total_count"] == 5
    assert [report["report_slug"] for report in last_page["reports"]] == ["report-6"]
    assert last_page["has_next_page"] is False
    assert beyond_page["reports"] == []
    assert beyond_page["total_count"] == 5


@pytest.mark.parametrize("params", [{"page": 0}, {"page_size": 0}, {"page_size": 101}])
def test_the_list_refuses_a_page_outside_its_bounds(
    api_client: TestClient, params: dict[str, int]
) -> None:
    response = api_client.get(_REPORTS_PATH, params=params)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_a_folded_name_lists_the_reports_of_its_chain_head(
    api_client: TestClient,
) -> None:
    response = api_client.get("/offices/ministries/health-and-welfare/reports")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == api_client.get(_REPORTS_PATH).json()


def test_a_former_ministry_lists_its_reports(api_client: TestClient) -> None:
    response = api_client.get("/offices/ministries/communications-and-works/reports")

    assert response.status_code == status.HTTP_200_OK
    assert [report["report_slug"] for report in response.json()["reports"]] == [
        "report-1"
    ]


def test_a_ministry_with_no_questions_lists_nothing(api_client: TestClient) -> None:
    response = api_client.get("/offices/ministries/law/reports")

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["reports"] == []
    assert body["total_count"] == 0
    assert body["has_next_page"] is False


@pytest.mark.parametrize("ministry_slug", ["speaker", "coordinating-health", "nowhere"])
def test_an_office_a_portfolio_and_an_unknown_slug_have_no_list(
    api_client: TestClient, ministry_slug: str
) -> None:
    response = api_client.get(f"/offices/ministries/{ministry_slug}/reports")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"]["error_code"] == "office.ministry_not_found"
