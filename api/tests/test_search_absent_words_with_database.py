from typing import Optional

import pytest
from fastapi.testclient import TestClient

pytestmark = [pytest.mark.database, pytest.mark.speech_rows]


def _get_absent_words(
    api_client: TestClient, query: str
) -> list[tuple[str, Optional[str]]]:
    response = api_client.get("/search/absent-words", params={"q": query})
    response.raise_for_status()
    return [
        (absent_word["typed_word"], absent_word["suggested_word"])
        for absent_word in response.json()["absent_words"]
    ]


@pytest.mark.parametrize(
    ("query", "absent_words"),
    [
        ("happyness", [("happyness", "happiness")]),
        ("happyness index", [("happyness", "happiness")]),
        ("quokka", [("quokka", None)]),
        ("quarentine center workers", [("quarentine", "quarantine")]),
        (
            "quarentine guidence",
            [("quarentine", "quarantine"), ("guidence", "guidance")],
        ),
    ],
)
def test_a_word_no_report_holds_is_named(
    api_client: TestClient,
    query: str,
    absent_words: list[tuple[str, Optional[str]]],
) -> None:
    assert _get_absent_words(api_client, query) == absent_words


@pytest.mark.parametrize(
    "query",
    [
        "labor shortage",
        "neighborhood center",
        "wellbeing",
        "greengov",
        "nea.gov.sg",
        "the of",
        '"quokka" -happyness quarentin*',
        "",
    ],
)
def test_a_search_of_held_or_unchecked_words_names_nothing(
    api_client: TestClient, query: str
) -> None:
    assert _get_absent_words(api_client, query) == []
