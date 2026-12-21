import pytest
from fastapi import status
from fastapi.testclient import TestClient

from enums import SearchSort
from exceptions.base import ErrorCode
from middleware import search_slot
from schemas.search import SearchReportMatchesResponse
from services import search as search_service

_SEARCH_PATH = "/search/report-matches"
_OVERFLOWING_INTEGER = 99_999_999_999
_NUL_BYTE = "\x00"
_LEE_KUAN_YEW_PERSON_ID = 29
_MINIMUM_SUM_STATEMENT_SLUGS = (
    "00069522-ZZ.00060190-ZZ_1#id022_19860825_S0004_T00111-ministerial-statement",
    "00069522-ZZ.00060175-ZZ_1#id010_19860825_S0004_T00121-ministerial-statement",
)
_GRADUATE_MOTHERS_SLUGS = (
    "00069469-ZZ.00059188-ZZ_1#id008_19840724_S0002_T00041-bill",
    "00069467-ZZ.00059175-ZZ_1#id006_19840702_S0002_T00022-motion",
    "00069466-ZZ.00059133-ZZ_1#id006_19840629_S0006_T00231-oral-answer",
    "00069461-ZZ.00059049-ZZ_1#id011_19840314_S0002_T00022-budget",
    "00069460-ZZ.00059034-ZZ_1#id007_19840313_S0002_T00021-budget",
    "00069459-ZZ.00059016-ZZ_1#id009_19840312_S0002_T00031-budget",
    "00069459-ZZ.00059013-ZZ_1#id006_19840312_S0003_T00041-oral-answer",
)
_MINIMUM_SUM_BUDGET_DEBATE_SLUG = (
    "00000515-XA.00064079-ZZ_1#id004_19940317_S0002_T00031-budget"
)
_TOP_RANK_COUNT = 10
# NOTE: each of these reports is found by the old read only through the paragraph's other words, which the word list cannot see: capabilities beside the compound capability-building, a root that starts a stop word, and a report an employ! NOT disabilit! search must leave out
_CAPABILITY_BUILDING_SLUG = (
    "00069422-ZZ.00058088-ZZ_1#id009_19810326_S0003_T00091-budget"
)
_WHERE_SLUG = "00069134-ZZ.00052131-ZZ_1#id014_19651217_S0004_T00291-oral-answer"
_THE_SLUG = "00069053-ZZ.00050912-ZZ_1#id012_19620116_S0003_T00053-motion"
_EMPLOYMENT_AND_DISABILITY_SLUG = "00075547-WA.00070775-ZZ_1"
_CAPABILITY_REPORT_COUNT = 100


def _get_body(api_client: TestClient, params: dict[str, str | int]) -> dict:
    response = api_client.get(_SEARCH_PATH, params=params)
    assert response.status_code == status.HTTP_200_OK
    return response.json()


def _get_slugs(body: dict) -> list[str]:
    return [result["report_slug"] for result in body["results"]]


@pytest.mark.parametrize(
    ("params", "expected_error_code"),
    [
        ({}, ErrorCode.SEARCH_FILTER_REQUIRED),
        ({"q": "-housing"}, ErrorCode.SEARCH_EXCLUDED_WORDS_ONLY),
        (
            {"q": "-housing", "person_id": _LEE_KUAN_YEW_PERSON_ID},
            ErrorCode.SEARCH_EXCLUDED_WORDS_ONLY,
        ),
        ({"q": "rent /3"}, ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND),
        ({"q": "co!"}, ErrorCode.SEARCH_WILDCARD_ROOT_TOO_SHORT),
    ],
)
def test_report_word_search_answers_422_with_its_error_code(
    api_client: TestClient,
    params: dict[str, str | int],
    expected_error_code: ErrorCode,
) -> None:
    response = api_client.get(_SEARCH_PATH, params=params)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert response.json()["detail"]["error_code"] == expected_error_code
    assert "cache-control" not in response.headers


@pytest.mark.parametrize(
    "params",
    [
        {"q": "housing", "page": search_service.MAX_SEARCH_PAGE + 1},
        {"q": "housing", "page_size": 101},
        {"q": f"housing{_NUL_BYTE}"},
        {"q": "housing", "person_id": _OVERFLOWING_INTEGER},
        {"q": "housing", "act": f"a{_NUL_BYTE}"},
    ],
)
def test_report_word_search_answers_422_for_out_of_range_input(
    api_client: TestClient, params: dict[str, str | int]
) -> None:
    response = api_client.get(_SEARCH_PATH, params=params)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_report_word_search_answers_429_while_every_slot_is_held(
    api_client: TestClient,
) -> None:
    slots = search_slot._search_slots
    for _ in range(search_slot._MAX_RUNNING_SEARCHES):
        assert slots.acquire(blocking=False)
    try:
        response = api_client.get(_SEARCH_PATH, params={"q": "housing"})
    finally:
        for _ in range(search_slot._MAX_RUNNING_SEARCHES):
            slots.release()

    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert response.json()["detail"]["error_code"] == ErrorCode.SEARCH_BUSY


@pytest.mark.database
@pytest.mark.speech_rows
@pytest.mark.parametrize("sort", list(SearchSort))
def test_report_word_search_answers_200_with_its_shape(
    api_client: TestClient, sort: SearchSort
) -> None:
    response = api_client.get(
        _SEARCH_PATH, params={"q": "housing grants", "sort": sort.value}
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["cache-control"] == "public, max-age=3600"
    body = response.json()
    assert (
        SearchReportMatchesResponse.model_validate(body).model_dump(mode="json") == body
    )
    assert body["results"]


@pytest.mark.database
@pytest.mark.speech_rows
@pytest.mark.parametrize(
    ("sort", "is_newest_first"),
    [(SearchSort.DATE, True), (SearchSort.OLDEST, False)],
)
def test_report_word_search_lists_by_date_when_asked(
    api_client: TestClient, sort: SearchSort, is_newest_first: bool
) -> None:
    body = _get_body(
        api_client, {"q": "hawker rent", "parliament_number": 14, "sort": sort.value}
    )

    sitting_dates = [result["sitting_date"] for result in body["results"]]
    assert sitting_dates != []
    assert sitting_dates == sorted(sitting_dates, reverse=is_newest_first)


@pytest.mark.database
@pytest.mark.speech_rows
@pytest.mark.parametrize(
    ("query", "expected_slugs"),
    [
        ("CPF Minimum Sum", _MINIMUM_SUM_STATEMENT_SLUGS),
        ("Graduate Mothers Scheme", _GRADUATE_MOTHERS_SLUGS),
    ],
)
def test_the_report_that_brought_in_a_scheme_ranks_in_the_top_ten(
    api_client: TestClient, query: str, expected_slugs: tuple[str, ...]
) -> None:
    body = _get_body(api_client, {"q": query})

    assert set(_get_slugs(body)[:_TOP_RANK_COUNT]) & set(expected_slugs)


@pytest.mark.database
@pytest.mark.speech_rows
def test_a_quoted_phrase_finds_only_the_report_that_holds_it(
    api_client: TestClient,
) -> None:
    body = _get_body(api_client, {"q": '"Minimum Sum now is fixed at"'})

    assert _get_slugs(body) == [_MINIMUM_SUM_BUDGET_DEBATE_SLUG]
    assert body["results"][0]["speech_ordinal"] is not None


@pytest.mark.database
@pytest.mark.speech_rows
def test_a_typed_and_finds_no_report_the_plain_words_miss(
    api_client: TestClient,
) -> None:
    params = {"parliament_number": 14}
    with_and = _get_body(api_client, {"q": "hawker AND rent increase", **params})
    without_and = _get_body(api_client, {"q": "hawker rent increase", **params})

    assert not with_and["is_total_capped"]
    assert 0 < with_and["total_count"] < without_and["total_count"]


@pytest.mark.database
@pytest.mark.speech_rows
def test_an_excluded_word_leaves_out_every_report_that_holds_it(
    api_client: TestClient,
) -> None:
    params = {"parliament_number": 14}
    with_word = _get_body(api_client, {"q": "hawker rent", **params})
    without_word = _get_body(api_client, {"q": "hawker rent -covid", **params})

    assert not with_word["is_total_capped"]
    assert 0 < without_word["total_count"] < with_word["total_count"]


@pytest.mark.database
@pytest.mark.speech_rows
def test_with_a_person_the_words_count_only_in_their_own_paragraphs(
    api_client: TestClient,
) -> None:
    params = {"q": "housing grants", "parliament_number": 5}
    everyone = _get_body(api_client, params)
    member = _get_body(api_client, {**params, "person_id": _LEE_KUAN_YEW_PERSON_ID})

    assert 0 < member["total_count"] < everyone["total_count"]
    assert all(result["speech_ordinal"] is not None for result in member["results"])


@pytest.mark.database
@pytest.mark.speech_rows
def test_words_that_are_all_stop_words_find_nothing(api_client: TestClient) -> None:
    body = _get_body(api_client, {"q": "the of"})

    assert body["results"] == []
    assert body["total_count"] == 0


def _get_day_params(
    query: str, parliament_number: int, sitting_date: str
) -> dict[str, str | int]:
    return {
        "q": query,
        "parliament_number": parliament_number,
        "date_from": sitting_date,
        "date_to": sitting_date,
    }


@pytest.mark.database
@pytest.mark.speech_rows
def test_a_wildcard_finds_a_report_that_holds_a_compound_of_its_root(
    api_client: TestClient,
) -> None:
    body = _get_body(api_client, _get_day_params("capabilit!", 5, "1981-03-26"))

    assert _CAPABILITY_BUILDING_SLUG in _get_slugs(body)


@pytest.mark.database
@pytest.mark.speech_rows
def test_a_wildcard_with_a_compound_in_its_root_finds_every_report_with_no_filter(
    api_client: TestClient,
) -> None:
    body = _get_body(api_client, {"q": "capabilit!"})

    assert body["total_count"] >= _CAPABILITY_REPORT_COUNT
    assert not body["is_total_capped"]


@pytest.mark.database
@pytest.mark.speech_rows
@pytest.mark.parametrize(
    ("query", "parliament_number", "sitting_date", "expected_slug"),
    [
        ("whe!", 1, "1965-12-17", _WHERE_SLUG),
        ("the!", 0, "1962-01-16", _THE_SLUG),
    ],
)
def test_a_wildcard_root_that_starts_a_stop_word_finds_the_reports_the_old_read_finds(
    api_client: TestClient,
    query: str,
    parliament_number: int,
    sitting_date: str,
    expected_slug: str,
) -> None:
    body = _get_body(
        api_client, _get_day_params(query, parliament_number, sitting_date)
    )

    assert expected_slug in _get_slugs(body)


@pytest.mark.database
@pytest.mark.speech_rows
def test_an_excluded_wildcard_leaves_out_a_report_held_through_a_compound_of_its_root(
    api_client: TestClient,
) -> None:
    with_word = _get_body(api_client, _get_day_params("employ!", 10, "2005-03-10"))
    without_word = _get_body(
        api_client, _get_day_params("employ! NOT disabilit!", 10, "2005-03-10")
    )

    assert _EMPLOYMENT_AND_DISABILITY_SLUG in _get_slugs(with_word)
    assert _EMPLOYMENT_AND_DISABILITY_SLUG not in _get_slugs(without_word)


@pytest.mark.database
@pytest.mark.speech_rows
@pytest.mark.parametrize(
    "query",
    ["employ! disability", "employ! disability zzqxv house"],
)
def test_a_wildcard_beside_plain_words_finds_the_report_that_holds_most_of_them(
    query: str, api_client: TestClient
) -> None:
    body = _get_body(api_client, _get_day_params(query, 10, "2005-03-10"))

    assert _EMPLOYMENT_AND_DISABILITY_SLUG in _get_slugs(body)
