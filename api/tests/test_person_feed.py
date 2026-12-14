import asyncio
import json
import xml.etree.ElementTree as ElementTree
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

import httpx
import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session
from starlette.applications import Starlette
from starlette.routing import Mount

from database.person import Person
from database.person_redirect import PersonRedirect
from database.report import Report
from database.speaker import Speaker
from enums import PreviewType, ReportType
from gateway import analytics as analytics_gateway
from middleware import frontend
from schemas.preview import PreviewData
from services import feed_count as feed_count_service
from services import person_feed as person_feed_service
from settings import settings
from utils.feed_reader_name import get_feed_reader_name, get_feed_subscriber_count

_SITE_URL = "https://hansard.example.sg"
_ATOM = "{http://www.w3.org/2005/Atom}"
_FEED_PATH = "/people/8/feed.xml"
_GOATCOUNTER_URL = "https://example.goatcounter.com"
_REAL_ASYNC_CLIENT = httpx.AsyncClient
_INOREADER = "Inoreader/1.0 (+http://www.inoreader.com/feed-fetcher; 3 subscribers; )"
_NEWSBLUR = "NewsBlur Feed Fetcher - 1 subscriber - http://www.newsblur.com/site/1"
_NETNEWSWIRE = "NetNewsWire (RSS Reader; https://netnewswire.com/)"
_BROWSER = "Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/130.0 Safari/537.36"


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


class _FakePerson:
    persons: list[Person] = []

    def __init__(self, session: Session):
        self.session = session

    def get(self, person_id: int) -> Optional[Person]:
        return next((person for person in self.persons if person.id == person_id), None)


class _FakePersonRedirect:
    def __init__(self, session: Session):
        self.session = session

    def get(self, old_person_id: int) -> Optional[PersonRedirect]:
        if old_person_id != 9:
            return None
        return PersonRedirect(old_person_id=9, person_id=8)


class _FakeMembership:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_person_id(self, person_id: int) -> list[Speaker]:
        return [
            Speaker(
                id=80,
                person_id=person_id,
                name="Lee Kuan Yew",
                party="PAP",
                parliament_number=1,
                is_legislative_assembly=False,
                is_member=True,
            )
        ]


class _FakeSpeech:
    report_id_to_ordinal: dict[Optional[int], int] = {}

    def __init__(self, session: Session):
        self.session = session

    def get_report_id_to_first_speech_ordinal_by_membership_ids(
        self, membership_ids: list[int]
    ) -> dict[Optional[int], int]:
        return self.report_id_to_ordinal


class _FakeReport:
    reports: list[Report] = []
    limits: list[int] = []

    def __init__(self, session: Session):
        self.session = session

    def get_all_ids_by_ids(
        self, report_ids: list[int], limit: int, offset: int
    ) -> list[int]:
        self.limits.append(limit)
        return sorted(report_ids)[offset : offset + limit]

    def get_by_ids(self, report_ids: list[int]) -> list[Report]:
        return [report for report in reversed(self.reports) if report.id in report_ids]


def _use_reports(monkeypatch: pytest.MonkeyPatch, reports: list[Report]) -> None:
    monkeypatch.setattr(_FakeReport, "reports", reports)
    monkeypatch.setattr(
        _FakeSpeech,
        "report_id_to_ordinal",
        {report.id: report.id + 1 for report in reports},
    )


@pytest.fixture
def feed_client(
    website_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> TestClient:
    monkeypatch.setattr(settings, "site_url", f"{_SITE_URL}/")
    monkeypatch.setattr(settings, "goatcounter_site_url", None)
    monkeypatch.setattr(person_feed_service, "CRUDPerson", _FakePerson)
    monkeypatch.setattr(person_feed_service, "CRUDPersonRedirect", _FakePersonRedirect)
    monkeypatch.setattr(person_feed_service, "CRUDMembership", _FakeMembership)
    monkeypatch.setattr(person_feed_service, "CRUDSpeech", _FakeSpeech)
    monkeypatch.setattr(person_feed_service, "CRUDReport", _FakeReport)
    monkeypatch.setattr(
        person_feed_service, "get_taken_down_report_ids", lambda session: [3]
    )
    monkeypatch.setattr(
        _FakePerson, "persons", [Person(id=8, canonical_name="Lee Kuan Yew")]
    )
    monkeypatch.setattr(_FakeReport, "limits", [])
    _use_reports(
        monkeypatch,
        [
            _get_report(1, "Ports & <Harbours>\n of  Singapore", "(Ministry of Law)"),
            _get_report(2, "Water", None),
            _get_report(3, "Taken down", None),
        ],
    )
    return website_client


def _get_entry_texts(feed_xml: bytes, tag: str) -> list[Optional[str]]:
    feed = ElementTree.fromstring(feed_xml)
    return [entry.findtext(f"{_ATOM}{tag}") for entry in feed.findall(f"{_ATOM}entry")]


def test_the_feed_holds_each_report_with_its_fields(feed_client: TestClient) -> None:
    response = feed_client.get(_FEED_PATH)

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["content-type"] == "application/atom+xml; charset=utf-8"
    assert response.headers["cache-control"] == "no-cache"
    assert response.headers["x-robots-tag"] == "noindex"
    feed = ElementTree.fromstring(response.content)
    assert feed.findtext(f"{_ATOM}id") == f"{_SITE_URL}{_FEED_PATH}"
    assert feed.findtext(f"{_ATOM}title") == "Lee Kuan Yew · Open Hansard"
    assert feed.findtext(f"{_ATOM}updated") == "2026-11-03T12:00:00+08:00"
    assert feed.findtext(f"{_ATOM}author/{_ATOM}name") == "Open Hansard"
    assert [link.get("href") for link in feed.findall(f"{_ATOM}link")] == [
        f"{_SITE_URL}{_FEED_PATH}",
        f"{_SITE_URL}/people/8-lee-kuan-yew",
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
        f"{_SITE_URL}/reports/report-1#s2",
        f"{_SITE_URL}/reports/report-2#s3",
    ]


def test_the_feed_asks_for_the_newest_100_reports(
    feed_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _use_reports(
        monkeypatch,
        [_get_report(row_id, "Water", None) for row_id in range(1, 121)],
    )

    response = feed_client.get(_FEED_PATH)

    assert _FakeReport.limits == [100]
    assert len(_get_entry_texts(response.content, "id")) == 100


def test_a_person_with_no_reports_gets_an_empty_feed(
    feed_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _use_reports(monkeypatch, [])

    response = feed_client.get(_FEED_PATH)

    feed = ElementTree.fromstring(response.content)
    assert feed.findall(f"{_ATOM}entry") == []
    assert feed.findtext(f"{_ATOM}updated") == "1955-04-22T12:00:00+08:00"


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


def test_a_merged_id_redirects_to_the_kept_feed(feed_client: TestClient) -> None:
    response = feed_client.get("/people/9/feed.xml", follow_redirects=False)

    assert response.status_code == status.HTTP_301_MOVED_PERMANENTLY
    assert response.headers["location"] == _FEED_PATH


def test_an_unknown_id_is_not_found(feed_client: TestClient) -> None:
    response = feed_client.get("/people/10/feed.xml")

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_there_is_no_feed_without_a_site_address(
    feed_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "site_url", None)

    response = feed_client.get(_FEED_PATH)

    assert response.status_code == status.HTTP_404_NOT_FOUND


def _get_page(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    site_url: Optional[str],
    path: str,
    person_name: str,
    ministry_feed_title: str,
) -> str:
    (tmp_path / "index.html").write_text(
        "<html><head><!--preview-tags--><!--/preview-tags--></head></html>"
    )
    preview = PreviewData(
        title=person_name or "People",
        description="",
        preview_type=PreviewType.WEBSITE,
        path=path,
        is_found=True,
        report_title="",
        person_name=person_name,
        ministry_feed_title=ministry_feed_title,
        sitting_date=None,
    )
    monkeypatch.setattr(
        frontend, "_get_page_preview", lambda path, ordinal, anchor: preview
    )
    monkeypatch.setattr(frontend, "get_page_text_html", lambda *arguments: "")
    client = TestClient(
        Starlette(routes=[Mount("/", app=frontend.FrontendFiles(tmp_path, site_url))])
    )
    return client.get(path).text


def test_a_person_page_links_to_its_feed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    page = _get_page(
        tmp_path, monkeypatch, _SITE_URL, "/people/8-lee-kuan-yew", "Lee Kuan Yew", ""
    )

    assert (
        '<link rel="alternate" type="application/atom+xml" '
        f'title="Lee Kuan Yew · Open Hansard" href="{_SITE_URL}{_FEED_PATH}" />'
    ) in page


def test_a_ministry_page_held_today_links_to_its_feed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    page = _get_page(
        tmp_path,
        monkeypatch,
        _SITE_URL,
        "/ministries/health",
        "",
        "Questions to Health",
    )

    assert (
        '<link rel="alternate" type="application/atom+xml" '
        f'title="Questions to Health · Open Hansard" href="{_SITE_URL}/ministries/health/feed.xml" />'
    ) in page


@pytest.mark.parametrize(
    ("site_url", "path", "person_name", "ministry_feed_title"),
    [
        (_SITE_URL, "/people", "", ""),
        (None, "/people/8-lee-kuan-yew", "Lee Kuan Yew", ""),
        (_SITE_URL, "/ministries/communications-and-works", "", ""),
        (None, "/ministries/health", "", "Questions to Health"),
    ],
)
def test_other_pages_carry_no_feed_link(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    site_url: Optional[str],
    path: str,
    person_name: str,
    ministry_feed_title: str,
) -> None:
    page = _get_page(
        tmp_path, monkeypatch, site_url, path, person_name, ministry_feed_title
    )

    assert "application/atom+xml" not in page


@pytest.mark.parametrize(
    ("user_agent", "reader_name", "subscriber_count"),
    [
        (_INOREADER, "Inoreader", 3),
        (_NEWSBLUR, "NewsBlur", 1),
        ("Feedbin feed-id:12 - 10 subscribers", "Feedbin", 10),
        ("Feedly/1.0 (+http://www.feedly.com/fetcher.html)", "Feedly", None),
        (_NETNEWSWIRE, "NetNewsWire", None),
        ("Reeder/5.4 CFNetwork/1410", "Reeder", None),
        ("Mozilla/5.0 Gecko/20100101 Thunderbird/128.0", "Thunderbird", None),
        ("Mozilla/5.0 (compatible; Miniflux/2.2)", "Miniflux", None),
        ("FreshRSS/1.24 (Linux; https://freshrss.org)", "FreshRSS", None),
    ],
)
def test_a_feed_reader_is_named_with_its_subscriber_count(
    user_agent: str, reader_name: str, subscriber_count: Optional[int]
) -> None:
    assert get_feed_reader_name(user_agent) == reader_name
    assert get_feed_subscriber_count(reader_name, user_agent) == subscriber_count


def test_a_browser_is_no_feed_reader() -> None:
    assert get_feed_reader_name(_BROWSER) is None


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


def _count_fetches(user_agents: list[str]) -> None:
    async def count() -> None:
        for user_agent in user_agents:
            feed_count_service.count_feed_fetch(_FEED_PATH, user_agent)
        await asyncio.gather(*feed_count_service._pending_count_tasks)

    asyncio.run(count())


def test_each_reader_is_counted_once_a_day_per_feed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    requests = _use_goatcounter(monkeypatch)

    _count_fetches([_INOREADER, _INOREADER, _NEWSBLUR, _NETNEWSWIRE, _BROWSER])

    hits = [json.loads(request.content)["hits"][0] for request in requests]
    assert [(hit["path"], hit["ref"]) for hit in hits] == [
        ("feed-subscribers/people/8/inoreader/3", "Inoreader"),
        ("feed-subscribers/people/8/newsblur/1", "NewsBlur"),
        ("feed-subscribers/people/8/netnewswire", "NetNewsWire"),
    ]


def test_a_new_number_from_the_same_reader_is_not_counted_again(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    requests = _use_goatcounter(monkeypatch)

    _count_fetches([_INOREADER, _INOREADER.replace("3 subscribers", "4 subscribers")])

    assert len(requests) == 1


def test_the_next_day_counts_again(monkeypatch: pytest.MonkeyPatch) -> None:
    requests = _use_goatcounter(monkeypatch)
    _count_fetches([_INOREADER])
    monkeypatch.setattr(
        feed_count_service, "get_singapore_date", lambda moment: date(2099, 1, 1)
    )

    _count_fetches([_INOREADER])

    assert len(requests) == 2


def test_a_feed_and_a_304_are_counted_and_a_redirect_is_not(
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
    feed_client.get("/people/9/feed.xml", follow_redirects=False)
    feed_client.get("/people/10/feed.xml")

    assert counted == [_FEED_PATH, _FEED_PATH]
