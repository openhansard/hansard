import xml.etree.ElementTree as ElementTree
from typing import Optional

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from database.engine import engine
from middleware.ministry_page import (
    MinistryPageKind,
    get_ministry_page_by_slug,
    get_ministry_page_reading,
)
from schemas.office import GetAllMinistriesResponse, GetMinistryReportsResponse
from settings import settings
from utils.ministry_slug import get_ministry_slug

pytestmark = pytest.mark.database
# NOTE: the scratch database holds no ministry rows (report_put_to, ministry and office_title_ministry are empty), so every test that needs a ministry page carries speech_rows, which selects the desktop copy
_NEEDS_MINISTRY_ROWS = pytest.mark.speech_rows

_SITE_URL = "https://hansard.example.sg"
_ATOM = "{http://www.w3.org/2005/Atom}"
_MAX_FEED_REPORTS = 100
_SEARCH_TOTAL_CAP = 1_000


def _get_index(api_client: TestClient) -> GetAllMinistriesResponse:
    response = api_client.get("/offices/ministries")
    return GetAllMinistriesResponse.model_validate(response.json())


def _get_ministry_slug_with_questions(api_client: TestClient) -> str:
    return next(
        entry.slug
        for entry in _get_index(api_client).ministries
        if entry.is_ministry_with_questions
    )


def _get_folded_and_head_slugs(api_client: TestClient) -> tuple[str, str]:
    index = _get_index(api_client)
    entries = [*index.ministries, *index.former_ministries]
    entry_slugs = {entry.slug for entry in entries}
    return next(
        (get_ministry_slug(rename.earlier_name), entry.slug)
        for entry in entries
        if entry.is_ministry_with_questions
        for rename in entry.renames
        if get_ministry_slug(rename.earlier_name) not in entry_slugs
    )


def _get_feed_report_slugs(feed_xml: bytes) -> list[Optional[str]]:
    feed = ElementTree.fromstring(feed_xml)
    return [
        entry.findtext(f"{_ATOM}id", default="").removeprefix(f"{_SITE_URL}/reports/")
        for entry in feed.findall(f"{_ATOM}entry")
    ]


@_NEEDS_MINISTRY_ROWS
def test_a_ministry_lists_its_reports_newest_first_with_their_shape(
    api_client: TestClient,
) -> None:
    ministry_slug = _get_ministry_slug_with_questions(api_client)

    response = api_client.get(f"/offices/ministries/{ministry_slug}/reports")

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["cache-control"] == "public, max-age=3600"
    body = response.json()
    assert GetMinistryReportsResponse.model_validate(body).model_dump(mode="json") == (
        body
    )
    sitting_dates = [report["sitting_date"] for report in body["reports"]]
    assert body["reports"]
    assert sitting_dates == sorted(sitting_dates, reverse=True)
    assert body["total_count"] >= len(body["reports"])


@_NEEDS_MINISTRY_ROWS
def test_a_page_after_the_first_continues_the_list(api_client: TestClient) -> None:
    ministry_slug = _get_ministry_slug_with_questions(api_client)
    path = f"/offices/ministries/{ministry_slug}/reports"

    whole_page = api_client.get(path, params={"page_size": 4}).json()
    first_page = api_client.get(path, params={"page_size": 2}).json()
    second_page = api_client.get(path, params={"page": 2, "page_size": 2}).json()

    assert first_page["has_next_page"] is True
    assert first_page["reports"] + second_page["reports"] == whole_page["reports"]
    assert first_page["total_count"] == whole_page["total_count"]


@_NEEDS_MINISTRY_ROWS
def test_the_count_is_the_count_of_the_search_the_page_links_to(
    api_client: TestClient,
) -> None:
    for entry in _get_index(api_client).ministries:
        if not entry.is_ministry_with_questions:
            continue
        search_body = api_client.get(
            "/search/reports", params={"ministry": entry.slug, "page_size": 1}
        ).json()
        if search_body["is_total_capped"]:
            continue
        list_body = api_client.get(
            f"/offices/ministries/{entry.slug}/reports", params={"page_size": 100}
        ).json()
        assert list_body["total_count"] == search_body["total_count"]
        assert list_body["total_count"] < _SEARCH_TOTAL_CAP
        return
    raise AssertionError("No ministry has a search total under the cap.")


@_NEEDS_MINISTRY_ROWS
def test_a_former_ministry_lists_its_reports(api_client: TestClient) -> None:
    former_slug = next(
        entry.slug
        for entry in _get_index(api_client).former_ministries
        if entry.is_ministry_with_questions
    )

    response = api_client.get(f"/offices/ministries/{former_slug}/reports")

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["total_count"] > 0


@_NEEDS_MINISTRY_ROWS
def test_a_ministry_page_with_no_questions_lists_nothing(
    api_client: TestClient,
) -> None:
    index = _get_index(api_client)
    with Session(engine) as session:
        ministry_page_reading = get_ministry_page_reading(session)
    slug_to_kind = {
        entry.slug: get_ministry_page_by_slug(ministry_page_reading, entry.slug).kind
        for entry in [*index.ministries, *index.former_ministries]
        if not entry.is_ministry_with_questions
    }

    ministry_answers = [
        api_client.get(f"/offices/ministries/{slug}/reports")
        for slug, kind in slug_to_kind.items()
        if kind == MinistryPageKind.MINISTRY
    ]
    portfolio_answers = [
        api_client.get(f"/offices/ministries/{slug}/reports")
        for slug, kind in slug_to_kind.items()
        if kind != MinistryPageKind.MINISTRY
    ]

    assert ministry_answers
    assert all(answer.status_code == status.HTTP_200_OK for answer in ministry_answers)
    assert all(answer.json()["reports"] == [] for answer in ministry_answers)
    assert all(answer.json()["total_count"] == 0 for answer in ministry_answers)
    assert all(
        answer.status_code == status.HTTP_404_NOT_FOUND for answer in portfolio_answers
    )


@_NEEDS_MINISTRY_ROWS
def test_an_office_a_portfolio_and_an_unknown_slug_have_no_list(
    api_client: TestClient,
) -> None:
    index = _get_index(api_client)

    answers = [
        api_client.get(f"/offices/ministries/{entry.slug}/reports")
        for entry in [index.portfolios[0], index.offices[0]]
    ]
    answers.append(api_client.get("/offices/ministries/no-such-ministry/reports"))

    assert [answer.status_code for answer in answers] == [status.HTTP_404_NOT_FOUND] * 3
    assert {answer.json()["detail"]["error_code"] for answer in answers} == {
        "office.ministry_not_found"
    }


@_NEEDS_MINISTRY_ROWS
def test_a_folded_name_lists_the_reports_of_its_chain_head(
    api_client: TestClient,
) -> None:
    folded_slug, head_slug = _get_folded_and_head_slugs(api_client)

    folded_body = api_client.get(f"/offices/ministries/{folded_slug}/reports").json()
    head_body = api_client.get(f"/offices/ministries/{head_slug}/reports").json()

    assert folded_body == head_body


@pytest.fixture
def feed_client(
    website_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> TestClient:
    monkeypatch.setattr(settings, "site_url", _SITE_URL)
    monkeypatch.setattr(settings, "goatcounter_site_url", None)
    return website_client


@_NEEDS_MINISTRY_ROWS
def test_a_ministry_feed_holds_the_first_rows_of_the_list(
    api_client: TestClient, feed_client: TestClient
) -> None:
    ministry_slug = _get_ministry_slug_with_questions(api_client)

    feed_response = feed_client.get(f"/ministries/{ministry_slug}/feed.xml")
    list_body = api_client.get(
        f"/offices/ministries/{ministry_slug}/reports",
        params={"page_size": _MAX_FEED_REPORTS},
    ).json()

    assert feed_response.status_code == status.HTTP_200_OK
    assert _get_feed_report_slugs(feed_response.content) == [
        report["report_slug"] for report in list_body["reports"]
    ]


@_NEEDS_MINISTRY_ROWS
def test_a_folded_name_redirects_to_the_feed_of_its_chain_head(
    api_client: TestClient, feed_client: TestClient
) -> None:
    folded_slug, head_slug = _get_folded_and_head_slugs(api_client)

    response = feed_client.get(
        f"/ministries/{folded_slug}/feed.xml", follow_redirects=False
    )

    assert response.status_code == status.HTTP_301_MOVED_PERMANENTLY
    assert response.headers["location"] == f"/ministries/{head_slug}/feed.xml"


@_NEEDS_MINISTRY_ROWS
def test_a_former_ministry_has_a_feed(
    api_client: TestClient, feed_client: TestClient
) -> None:
    former_slug = next(
        entry.slug
        for entry in _get_index(api_client).former_ministries
        if entry.is_ministry_with_questions
    )

    response = feed_client.get(f"/ministries/{former_slug}/feed.xml")

    assert response.status_code == status.HTTP_200_OK
    assert _get_feed_report_slugs(response.content)


@_NEEDS_MINISTRY_ROWS
def test_an_office_a_portfolio_and_an_unknown_slug_have_no_feed(
    api_client: TestClient, feed_client: TestClient
) -> None:
    index = _get_index(api_client)

    status_codes = [
        feed_client.get(f"/ministries/{slug}/feed.xml").status_code
        for slug in (index.portfolios[0].slug, index.offices[0].slug, "no-such-one")
    ]

    assert status_codes == [status.HTTP_404_NOT_FOUND] * 3


def test_an_unknown_slug_has_no_list_and_no_feed(
    api_client: TestClient, feed_client: TestClient
) -> None:
    list_response = api_client.get("/offices/ministries/no-such-ministry/reports")
    feed_response = feed_client.get("/ministries/no-such-ministry/feed.xml")

    assert list_response.status_code == status.HTTP_404_NOT_FOUND
    assert list_response.json()["detail"]["error_code"] == "office.ministry_not_found"
    assert feed_response.status_code == status.HTTP_404_NOT_FOUND
