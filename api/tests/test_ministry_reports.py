import asyncio
import json
import xml.etree.ElementTree as ElementTree
from datetime import date, datetime, timedelta
from typing import Optional
from unittest.mock import MagicMock

import httpx
import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from database.ministry import Ministry
from database.report import Report
from enums import ReportType
from exceptions.office import OfficeMinistryNotFoundException
from gateway import analytics as analytics_gateway
from middleware import ministry_report as ministry_report_middleware
from middleware.ministry_page import (
    MinistryPage,
    MinistryPageKind,
    MinistryPagePart,
    MinistryPageReading,
)
from schemas.office import GetMinistryResponse
from services import feed_count as feed_count_service
from services import ministry_report as ministry_report_service
from services import preview as preview_service
from settings import settings

_SITE_URL = "https://hansard.example.sg"
_ATOM = "{http://www.w3.org/2005/Atom}"
_FEED_PATH = "/ministries/health/feed.xml"
_REPORTS_PATH = "/offices/ministries/health/reports"
_GOATCOUNTER_URL = "https://example.goatcounter.com"
_REAL_ASYNC_CLIENT = httpx.AsyncClient
_INOREADER = "Inoreader/1.0 (+http://www.inoreader.com/feed-fetcher; 3 subscribers; )"
_HEALTH_MINISTRY_ID = 1
_HEALTH_AND_WELFARE_MINISTRY_ID = 2
_COMMUNICATIONS_AND_WORKS_MINISTRY_ID = 3
_NO_QUESTIONS_MINISTRY_ID = 4
_TAKEN_DOWN_REPORT_ID = 3
_FIRST_SITTING_DATE_OF_ARCHIVE_NOON = "1955-04-22T12:00:00+08:00"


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
    monkeypatch.setattr(settings, "site_url", f"{_SITE_URL}/")
    monkeypatch.setattr(settings, "goatcounter_site_url", None)
    monkeypatch.setattr(ministry_report_middleware, "CRUDReport", _FakeReport)
    monkeypatch.setattr(ministry_report_service, "CRUDSpeech", _FakeSpeech)
    monkeypatch.setattr(ministry_report_service, "CRUDDivision", _FakeDivision)
    monkeypatch.setattr(
        ministry_report_middleware,
        "get_ministry_page_reading",
        lambda session: _get_reading(),
    )
    monkeypatch.setattr(
        ministry_report_middleware,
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


@pytest.fixture
def feed_client(website_client: TestClient) -> TestClient:
    return website_client


def _get_entry_texts(feed_xml: bytes, tag: str) -> list[Optional[str]]:
    feed = ElementTree.fromstring(feed_xml)
    return [entry.findtext(f"{_ATOM}{tag}") for entry in feed.findall(f"{_ATOM}entry")]


def test_the_feed_holds_the_reports_put_to_the_ministry_with_their_fields(
    feed_client: TestClient,
) -> None:
    response = feed_client.get(_FEED_PATH)

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["content-type"] == "application/atom+xml; charset=utf-8"
    assert response.headers["cache-control"] == "no-cache"
    assert response.headers["x-robots-tag"] == "noindex"
    feed = ElementTree.fromstring(response.content)
    assert feed.findtext(f"{_ATOM}id") == f"{_SITE_URL}{_FEED_PATH}"
    assert feed.findtext(f"{_ATOM}title") == "Questions to Health · Open Hansard"
    assert feed.findtext(f"{_ATOM}updated") == "2026-11-03T12:00:00+08:00"
    assert feed.findtext(f"{_ATOM}author/{_ATOM}name") == "Open Hansard"
    assert [link.get("href") for link in feed.findall(f"{_ATOM}link")] == [
        f"{_SITE_URL}{_FEED_PATH}",
        f"{_SITE_URL}/ministries/health",
    ]
    assert _get_entry_texts(response.content, "id") == [
        f"{_SITE_URL}/reports/report-1",
        f"{_SITE_URL}/reports/report-2",
    ]
    assert _get_entry_texts(response.content, "title") == [
        "Ports & <Harbours> of Singapore",
        "Water",
    ]
    assert _get_entry_texts(response.content, "published") == [
        "2026-11-03T12:00:00+08:00",
        "2026-11-02T12:00:00+08:00",
    ]
    assert _get_entry_texts(response.content, "summary") == [
        "Oral answer. 3 November 2026. (Ministry of Law)",
        "Oral answer. 2 November 2026",
    ]
    assert [link.get("href") for link in feed.findall(f"{_ATOM}entry/{_ATOM}link")] == [
        f"{_SITE_URL}/reports/report-1",
        f"{_SITE_URL}/reports/report-2",
    ]


def test_the_feed_asks_for_the_newest_100_reports(
    feed_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _use_reports(
        monkeypatch,
        [_get_report(row_id, "Water", None) for row_id in range(1, 121)],
        list(range(1, 121)),
    )

    response = feed_client.get(_FEED_PATH)

    assert _FakeReport.limits == [100]
    assert len(_get_entry_texts(response.content, "id")) == 100
    assert (
        _get_entry_texts(response.content, "id")[0] == f"{_SITE_URL}/reports/report-1"
    )


def test_the_feed_items_are_the_first_100_rows_of_the_list(
    feed_client: TestClient, api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _use_reports(
        monkeypatch,
        [_get_report(row_id, "Water", None) for row_id in range(1, 121)],
        list(range(1, 121)),
    )

    feed_response = feed_client.get(_FEED_PATH)
    list_response = api_client.get(_REPORTS_PATH, params={"page_size": 100})

    assert _get_entry_texts(feed_response.content, "id") == [
        f"{_SITE_URL}/reports/{report['report_slug']}"
        for report in list_response.json()["reports"]
    ]
    assert list_response.json()["total_count"] == 119
    assert list_response.json()["has_next_page"] is True


def test_a_ministry_with_no_questions_gets_an_empty_feed(
    feed_client: TestClient,
) -> None:
    response = feed_client.get("/ministries/law/feed.xml")

    assert response.status_code == status.HTTP_200_OK
    feed = ElementTree.fromstring(response.content)
    assert feed.findall(f"{_ATOM}entry") == []
    assert feed.findtext(f"{_ATOM}updated") == _FIRST_SITTING_DATE_OF_ARCHIVE_NOON


def test_a_former_ministry_has_a_feed(feed_client: TestClient) -> None:
    response = feed_client.get("/ministries/communications-and-works/feed.xml")

    assert response.status_code == status.HTTP_200_OK
    assert _get_entry_texts(response.content, "id") == [f"{_SITE_URL}/reports/report-1"]


@pytest.mark.parametrize("sent_form", ["{weak}", "{strong}", '"other", {strong}', "*"])
def test_a_reader_that_holds_the_feed_gets_304(
    feed_client: TestClient, sent_form: str
) -> None:
    weak_entity_tag = feed_client.get(_FEED_PATH).headers["etag"]
    if_none_match = sent_form.format(
        weak=weak_entity_tag, strong=weak_entity_tag.removeprefix("W/")
    )

    response = feed_client.get(_FEED_PATH, headers={"If-None-Match": if_none_match})

    assert weak_entity_tag.startswith('W/"')
    assert response.status_code == status.HTTP_304_NOT_MODIFIED
    assert response.content == b""
    assert response.headers["etag"] == weak_entity_tag


def test_a_reader_with_another_tag_gets_the_feed(feed_client: TestClient) -> None:
    response = feed_client.get(_FEED_PATH, headers={"If-None-Match": 'W/"deadbeef"'})

    assert response.status_code == status.HTTP_200_OK


def test_head_is_answered(feed_client: TestClient) -> None:
    response = feed_client.head(_FEED_PATH)

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["content-type"] == "application/atom+xml; charset=utf-8"


def test_a_folded_name_redirects_to_the_feed_of_its_chain_head(
    feed_client: TestClient,
) -> None:
    response = feed_client.get(
        "/ministries/health-and-welfare/feed.xml", follow_redirects=False
    )

    assert response.status_code == status.HTTP_301_MOVED_PERMANENTLY
    assert response.headers["location"] == _FEED_PATH


@pytest.mark.parametrize("ministry_slug", ["speaker", "coordinating-health", "nowhere"])
def test_an_office_a_portfolio_and_an_unknown_slug_have_no_feed(
    feed_client: TestClient, ministry_slug: str
) -> None:
    response = feed_client.get(
        f"/ministries/{ministry_slug}/feed.xml", follow_redirects=False
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_there_is_no_feed_without_a_site_address(
    feed_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "site_url", None)

    response = feed_client.get(_FEED_PATH)

    assert response.status_code == status.HTTP_404_NOT_FOUND


def _use_goatcounter(monkeypatch: pytest.MonkeyPatch) -> list[httpx.Request]:
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(status.HTTP_202_ACCEPTED)

    def build_client(timeout: float) -> httpx.AsyncClient:
        return _REAL_ASYNC_CLIENT(
            transport=httpx.MockTransport(answer), timeout=timeout
        )

    monkeypatch.setattr(settings, "goatcounter_site_url", _GOATCOUNTER_URL)
    monkeypatch.setattr(settings, "goatcounter_api_token", "test-token")
    monkeypatch.setattr(analytics_gateway.httpx, "AsyncClient", build_client)
    monkeypatch.setattr(feed_count_service, "_date_to_counted_reader_keys", {})
    return requests


def test_a_ministry_feed_fetch_is_counted_under_the_ministries_event_path(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    requests = _use_goatcounter(monkeypatch)

    async def count() -> None:
        feed_count_service.count_feed_fetch(_FEED_PATH, _INOREADER)
        await asyncio.gather(*feed_count_service._pending_count_tasks)

    asyncio.run(count())

    hits = [json.loads(request.content)["hits"][0] for request in requests]
    assert [(hit["path"], hit["ref"]) for hit in hits] == [
        ("feed-subscribers/ministries/health/inoreader/3", "Inoreader")
    ]


def test_a_feed_and_a_304_are_counted_and_a_redirect_and_a_404_are_not(
    feed_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    counted: list[str] = []
    monkeypatch.setattr(
        feed_count_service,
        "count_feed_fetch",
        lambda feed_path, user_agent: counted.append(feed_path),
    )
    entity_tag = feed_client.get(_FEED_PATH).headers["etag"]

    feed_client.get(_FEED_PATH, headers={"If-None-Match": entity_tag})
    feed_client.get("/ministries/health-and-welfare/feed.xml", follow_redirects=False)
    feed_client.get("/ministries/speaker/feed.xml")

    assert counted == [_FEED_PATH, _FEED_PATH]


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
                "subtitle": "(Ministry of Law)",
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
                "subtitle": "",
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


def _get_ministry_response(
    slug: str, name: str, is_former: bool, is_ministry_with_questions: bool
) -> GetMinistryResponse:
    return GetMinistryResponse(
        slug=slug,
        name=name,
        is_former=is_former,
        names=[],
        see_also=[],
        holders=[],
        is_ministry_with_questions=is_ministry_with_questions,
    )


@pytest.mark.parametrize(
    ("is_former", "is_ministry_with_questions", "feed_title"),
    [
        (False, True, "Questions to Health"),
        (True, True, ""),
        (False, False, ""),
        (True, False, ""),
    ],
)
def test_only_a_ministry_held_today_with_questions_carries_a_feed_title(
    monkeypatch: pytest.MonkeyPatch,
    is_former: bool,
    is_ministry_with_questions: bool,
    feed_title: str,
) -> None:
    monkeypatch.setattr(preview_service, "_cache_key_to_cached_preview", {})
    monkeypatch.setattr(
        preview_service,
        "get_ministry",
        lambda ministry_slug, session: _get_ministry_response(
            "health", "Health", is_former, is_ministry_with_questions
        ),
    )

    preview = preview_service.get_preview("/ministries/health", None, None, MagicMock())

    assert preview.is_found
    assert preview.path == "/ministries/health"
    assert preview.ministry_feed_title == feed_title


def test_an_unknown_ministry_slug_carries_no_feed_title(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(preview_service, "_cache_key_to_cached_preview", {})

    def get_missing_ministry(
        ministry_slug: str, session: Session
    ) -> GetMinistryResponse:
        raise OfficeMinistryNotFoundException

    monkeypatch.setattr(preview_service, "get_ministry", get_missing_ministry)

    preview = preview_service.get_preview(
        "/ministries/nowhere", None, None, MagicMock()
    )

    assert not preview.is_found
    assert preview.ministry_feed_title == ""
