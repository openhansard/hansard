import pytest
from fastapi import status
from fastapi.testclient import TestClient

from crud.report_search import (
    CRUDReportSearch,
    CRUDReportSearchWildcardWord,
    CRUDReportSearchWord,
)
from middleware import search_slot

_HELD_LEXEMES = frozenset(("hotel", "stays", "well-being"))
_WORD_TO_REPORT_COUNT = {"quarantine": 900, "happiness": 19}


def _get_fake_tsquery_texts(
    _: CRUDReportSearch, websearch_queries: list[str]
) -> dict[str, str]:
    return {
        websearch_query: " & ".join(
            f"'{word.lower()}'" for word in websearch_query.split()
        )
        for websearch_query in websearch_queries
    }


@pytest.fixture
def fake_word_lists(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        CRUDReportSearch,
        "get_websearch_query_to_tsquery_text_by_websearch_queries",
        _get_fake_tsquery_texts,
    )
    monkeypatch.setattr(
        CRUDReportSearchWord,
        "get_all_lexemes_by_lexemes",
        lambda _, lexemes: [lexeme for lexeme in lexemes if lexeme in _HELD_LEXEMES],
    )
    monkeypatch.setattr(
        CRUDReportSearchWildcardWord,
        "get_word_to_report_count_by_words",
        lambda _, words: {
            word: _WORD_TO_REPORT_COUNT[word]
            for word in words
            if word in _WORD_TO_REPORT_COUNT
        },
    )


@pytest.mark.usefixtures("fake_word_lists")
def test_each_absent_word_comes_with_its_suggestion_or_none(
    api_client: TestClient,
) -> None:
    response = api_client.get(
        "/search/absent-words",
        params={"q": "Quarentine hotel happyness stays quokka"},
    )

    assert response.json() == {
        "absent_words": [
            {"typed_word": "Quarentine", "suggested_word": "quarantine"},
            {"typed_word": "happyness", "suggested_word": None},
            {"typed_word": "quokka", "suggested_word": None},
        ]
    }


@pytest.mark.usefixtures("fake_word_lists")
def test_a_word_found_in_its_other_spelling_is_not_absent(
    api_client: TestClient,
) -> None:
    response = api_client.get("/search/absent-words", params={"q": "wellbeing"})

    assert response.json() == {"absent_words": []}


@pytest.mark.usefixtures("fake_word_lists")
@pytest.mark.parametrize("query", ["a" * 257, "housing\x00", "housing /3", "ab!"])
def test_a_query_a_search_would_refuse_is_refused(
    api_client: TestClient, query: str
) -> None:
    response = api_client.get("/search/absent-words", params={"q": query})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


@pytest.mark.usefixtures("fake_word_lists")
def test_the_thirty_first_request_in_a_minute_answers_429(
    api_client: TestClient,
) -> None:
    for number in range(30):
        response = api_client.get("/search/absent-words", params={"q": f"q{number}"})
        assert response.status_code == status.HTTP_200_OK

    response = api_client.get("/search/absent-words", params={"q": "quokka"})

    assert response.json()["detail"]["error_code"] == "search.rate_limited"


def test_it_answers_429_while_every_search_slot_is_held(
    api_client: TestClient,
) -> None:
    slots = search_slot._search_slots
    for _ in range(search_slot._MAX_RUNNING_SEARCHES):
        assert slots.acquire(blocking=False)
    try:
        response = api_client.get("/search/absent-words", params={"q": "quokka"})
    finally:
        for _ in range(search_slot._MAX_RUNNING_SEARCHES):
            slots.release()

    assert response.json()["detail"]["error_code"] == "search.busy"
