import pytest
from fastapi.testclient import TestClient
from sqlalchemy import ColumnElement, Text, cast, func, literal, or_
from sqlmodel import Session, col, select

from crud.report_search import CRUDReportSearch
from database.engine import engine
from database.report import Report
from database.speech import Speech
from services.search import (
    _REPORT_MATCH_LENGTH_NORMALIZATION,
    _REPORT_MATCH_MAX_CHARACTER_COUNT,
    _REPORT_MATCH_TERM_FREQUENCY_SATURATION,
    _REPORT_MATCH_TITLE_MENTION_BONUS,
)
from utils.search_query import (
    ReportSearchGroup,
    get_report_search_groups,
    get_report_search_websearch_queries,
)
from utils.spelling_names import SPELLING_NAMES
from utils.text_search import (
    TEXT_SEARCH_CONFIGURATION,
    get_match_filter,
    get_rank_tsquery,
)

pytestmark = [pytest.mark.database, pytest.mark.speech_rows]

_COUNT_LIMIT = 2_000_000
_MAX_PREFILTER_COMBINATION_COUNT = 56
_TOP_COUNT = 10
_ORGANIZE_PATTERN = "(?<![[:alnum:]])organiz(?:ations?|ational(?:ly)?|e[ds]?|ers?|ing|able)(?![[:alnum:]])"


def _get_speech_count(*filters: ColumnElement) -> int:
    with Session(engine) as session:
        statement = select(func.count()).select_from(Speech).where(*filters)
        return session.exec(statement).one()


def _get_search_count(query: str) -> int:
    return _get_speech_count(
        get_match_filter(query, Speech.transcript_tsv, Speech.transcript)  # type: ignore[arg-type]
    )


def _get_word_match(word: str) -> ColumnElement:
    return col(Speech.transcript_tsv).op("@@")(
        func.websearch_to_tsquery(TEXT_SEARCH_CONFIGURATION, word)
    )


def _get_report_search_groups(
    query: str, session: Session
) -> tuple[ReportSearchGroup, ...]:
    return get_report_search_groups(
        query,
        CRUDReportSearch(
            session
        ).get_websearch_query_to_tsquery_text_by_websearch_queries(
            list(get_report_search_websearch_queries(query))
        ),
    )


def _get_top_report_titles(query: str) -> list[str]:
    with Session(engine) as session:
        report_ids = (
            CRUDReportSearch(session)
            .get_all_report_ids_by_report_search_groups_filtered_by_relevance(
                _get_report_search_groups(query, session),
                None,
                None,
                None,
                None,
                None,
                [],
                None,
                _REPORT_MATCH_TERM_FREQUENCY_SATURATION,
                _REPORT_MATCH_LENGTH_NORMALIZATION,
                _REPORT_MATCH_TITLE_MENTION_BONUS,
                _REPORT_MATCH_MAX_CHARACTER_COUNT,
                _MAX_PREFILTER_COMBINATION_COUNT,
                _TOP_COUNT,
                0,
            )
            .report_ids
        )
        statement = select(Report.id, Report.title).where(
            col(Report.id).in_(report_ids)
        )
        report_id_to_title = dict(session.exec(statement).all())
    return [report_id_to_title[report_id] for report_id in report_ids]


def _get_report_match_count(query: str) -> int:
    with Session(engine) as session:
        return CRUDReportSearch(session).get_count_by_report_search_groups_filtered(
            _get_report_search_groups(query, session),
            None,
            None,
            None,
            None,
            None,
            [],
            None,
            _MAX_PREFILTER_COMBINATION_COUNT,
            _COUNT_LIMIT,
        )


@pytest.mark.parametrize(
    ("first_query", "second_query"),
    [
        ("labour", "labor"),
        ("centre", "center"),
        ("recognise", "recognize"),
        ("wellbeing", "well-being"),
        ("preschool", "pre-school"),
    ],
)
def test_both_spellings_find_the_same_number_of_speeches_and_reports(
    first_query: str, second_query: str
) -> None:
    assert _get_search_count(first_query) == _get_search_count(second_query)
    assert _get_report_match_count(first_query) == _get_report_match_count(second_query)


@pytest.mark.parametrize(
    ("query", "typed_word"),
    [('"labour"', "labour"), ("labour /3 labour", None), ("#labour", "labour")],
)
def test_a_search_that_keeps_its_spelling_finds_the_typed_word_only(
    api_client: TestClient, query: str, typed_word: str | None
) -> None:
    response = api_client.get("/search/divisions", params={"q": query}).json()

    assert response["added_forms"] == []
    if typed_word is not None:
        assert _get_search_count(query) <= _get_speech_count(
            _get_word_match(typed_word)
        )


def test_organisation_counts_no_paragraph_that_only_holds_organ() -> None:
    assert _get_search_count("organisation") == _get_speech_count(
        or_(
            _get_word_match("organisation"),
            _get_word_match("organizational"),
            _get_word_match("organization")
            & col(Speech.transcript).regexp_match(_ORGANIZE_PATTERN, flags="i"),
        )
    )


@pytest.mark.parametrize(
    ("first_query", "second_query"),
    [
        ("hawker rent labour", "hawker rent labor"),
        ("hawker wellbeing", "hawker well-being"),
    ],
)
def test_a_spelled_word_counts_once_in_report_matches(
    first_query: str, second_query: str
) -> None:
    assert _get_report_match_count(first_query) == _get_report_match_count(second_query)


def test_the_name_given_for_a_word_is_a_form_its_search_finds() -> None:
    with Session(engine) as session:
        unfound_names = [
            spelling_name
            for spelling_name in SPELLING_NAMES
            if not session.exec(
                select(
                    get_match_filter(
                        spelling_name.typed_word,
                        func.to_tsvector(
                            TEXT_SEARCH_CONFIGURATION, spelling_name.other_spelling
                        ),
                        literal(spelling_name.other_spelling),
                    )
                )
            ).one()
        ]

    assert unfound_names == []


def test_an_organ_in_a_report_does_not_count_as_an_organisation() -> None:
    titles = _get_top_report_titles("organising medical trade")

    assert not any("ORGAN TRANSPLANT" in title for title in titles)


def test_a_title_that_prints_the_organisation_word_keeps_its_count() -> None:
    assert "VOLUNTARY WELFARE ORGANIZATIONS" in _get_top_report_titles("organisation")


@pytest.mark.parametrize("query", ["organisation", "organisation donation"])
def test_relevance_does_not_rank_a_paragraph_by_its_organs(query: str) -> None:
    with Session(engine) as session:
        rank_tsquery_text = session.exec(
            select(cast(get_rank_tsquery(query), Text))
        ).one()

    assert "'organ'" not in rank_tsquery_text
    assert "'organis'" in rank_tsquery_text
