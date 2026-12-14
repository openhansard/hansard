import pytest
from fastapi import status
from fastapi.testclient import TestClient

from schemas.office import GetAllMinistriesResponse, GetMinistryReportsResponse
from utils.ministry_slug import get_ministry_slug

pytestmark = pytest.mark.database
# NOTE: the scratch database holds no ministry rows (report_put_to, ministry and office_title_ministry are empty), so every test that needs a ministry page carries speech_rows, which selects the desktop copy
_NEEDS_MINISTRY_ROWS = pytest.mark.speech_rows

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
    answers = [
        api_client.get(f"/offices/ministries/{entry.slug}/reports")
        for entry in [*index.ministries, *index.former_ministries]
        if not entry.is_ministry_with_questions
    ]
    empty_bodies = [
        answer.json() for answer in answers if answer.status_code == status.HTTP_200_OK
    ]

    assert empty_bodies
    assert all(body["reports"] == [] for body in empty_bodies)
    assert all(body["total_count"] == 0 for body in empty_bodies)
    assert all(
        answer.status_code in (status.HTTP_200_OK, status.HTTP_404_NOT_FOUND)
        for answer in answers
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


def test_an_unknown_slug_has_no_list(api_client: TestClient) -> None:
    response = api_client.get("/offices/ministries/no-such-ministry/reports")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"]["error_code"] == "office.ministry_not_found"
