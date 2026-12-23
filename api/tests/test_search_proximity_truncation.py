from collections.abc import Iterator

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlalchemy import Float, func, text
from sqlmodel import Session, select

from crud.speech import CRUDSpeech
from database.engine import engine
from database.speech import Speech
from enums import SearchSort
from exceptions.base import ErrorCode
from utils.text_search import (
    TEXT_SEARCH_CONFIGURATION,
    get_match_filter,
    get_rank_tsquery,
)

pytestmark = [pytest.mark.database, pytest.mark.speech_rows]

_COUNT_LIMIT = 2_000_000
_PAGE_SIZE = 20
_SEARCH_PATH = "/search/speeches"
_LEE_KUAN_YEW_PERSON_ID = 29
_LEE_KUAN_YEW_PARLIAMENT_NUMBER = 5
_RENT_FOR_HAWKERS_SPEECH_ID = 1_114_738
_RENT_FOR_HAWKERS_PHRASE = "rent for hawkers"
_INDEX_SCAN_OFF = "SET LOCAL enable_indexscan = off"
_BITMAP_SCAN_OFF = "SET LOCAL enable_bitmapscan = off"

_SPACE_QUERY = "hawker rent"
_AND_QUERY = "hawker AND rent"
_EITHER_ORDER_QUERY = "law /3 order"
_EITHER_ORDER_SPELLINGS = ("law w/3 order", "law near/3 order", "law NEAR/3 order")
_ORDERED_QUERY = "law +3 order"
_ORDERED_SPELLINGS = ("law pre/3 order", "law onear/3 order")
_NEAR_QUERY = "law NEAR order"
_TEN_WORDS_QUERY = "law /10 order"
_TWENTY_FIVE_WORDS_QUERY = "government /25 policy"
_SENTENCE_SPELLINGS = ("government /s policy", "government w/s policy")
_ORDERED_TWENTY_FIVE_WORDS_QUERY = "hawker +25 rent"
_ORDERED_SENTENCE_SPELLINGS = ("hawker +s rent", "hawker pre/s rent")
_SAME_PARAGRAPH_SPELLINGS = (
    "hawker & rent",
    "hawker /p rent",
    "hawker w/p rent",
    "hawker +p rent",
    "hawker pre/p rent",
)
_LONG_DISTANCE_QUERY = "government /50 policy"
_LONG_DISTANCE_AS_AND_QUERY = "government policy"
_NEGATED_CONNECTOR_QUERY = "trust NOT w/5 charitable"
_NEGATED_CONNECTOR_LEFT_QUERY = "trust"
_NEGATED_CONNECTOR_NEAR_QUERY = "trust /5 charitable"
_EXCLUDED_UNIT_QUERY = "tax taxation % income /3 tax taxation"
_EXCLUDED_UNIT_KEPT_QUERY = "tax taxation"
_EXCLUDED_UNIT_LEFT_OUT_QUERY = "tax taxation income /3 tax"
_EXCLUDED_UNIT_NOT_QUERY = "tax NOT income /3 tax"
_EXCLUDED_UNIT_PERCENT_QUERY = "tax % income /3 tax"
_SAME_PARAGRAPH_UNIT_QUERY = "tax % income /p rate"
_SAME_PARAGRAPH_UNIT_KEPT_QUERY = "tax"
_SAME_PARAGRAPH_UNIT_LEFT_OUT_QUERY = "tax income rate"
_SAME_PARAGRAPH_UNIT_SPELLINGS = (
    "tax % income & rate",
    "tax % income w/p rate",
    "tax % income +p rate",
    "tax % income pre/p rate",
    "tax % income /50 rate",
)
_MIXED_UNIT_QUERY = "tax % income /3 tax /p rate"
_MIXED_UNIT_LEFT_OUT_QUERY = "tax rate income /3 tax"
_SPACE_ENDS_UNIT_QUERY = "tax % income /p rate duty"
_SPACE_ENDS_UNIT_KEPT_QUERY = "tax duty"
_SPACE_ENDS_UNIT_LEFT_OUT_QUERY = "tax duty income rate"
_EXCLUSION_QUERY = "hawker -Covid"
_EXCLUSION_SPELLINGS = (
    "hawker AND NOT Covid",
    "hawker BUT NOT Covid",
    "hawker % Covid",
)
_EXCLAMATION_TRUNCATION_QUERY = "crim!"
_ASTERISK_TRUNCATION_QUERY = "crim*"
_WILDCARD_AND_PRINTED_FORMS = (
    ("crim!", '"crime"'),
    ("crim!", '"criminal"'),
    ("crim!", '"crim"'),
    ("negligen!", '"negligence"'),
    ("negligen!", '"negligent"'),
    ("negligen!", '"negligently"'),
    ("organi?ation", '"organisation"'),
    ("organi?ation", '"organization"'),
    ("Moham*d", '"Mohamed"'),
    ("employ!", '"re-employment"'),
    ("organi?ation", '"organisation-wide"'),
)
_EXACT_WORD_MARK_QUERY = "#negligence"
_EXACT_WORD_QUOTED_QUERY = '"negligence"'
_QUOTED_MARK_QUERY = '"crim!"'
_QUOTED_LETTERS_QUERY = '"crim"'
_PROVISION_SHORTHANDS_AND_QUOTES = (
    ("ss 33A", '"sections 33A"'),
    ("Art 12", '"article 12"'),
)
_STOP_WORD_OPERAND_QUERY = "rule /2 of"
_STOP_WORD_OPERAND_KEPT_QUERY = "rule"
_ORDERED_POLICY_QUERY = "government +3 policy"
_EITHER_ORDER_POLICY_QUERY = "government /3 policy"
_POSSESSIVE_QUERY = 'government +1 policy "government\'s policy"'
_POSSESSIVE_PHRASE_QUERY = '"government\'s policy"'
_WILDCARD_CONNECTOR_QUERY = 'crim! /3 law "criminal law"'
_WILDCARD_CONNECTOR_PHRASE_QUERY = '"criminal law"'
_LATER_WORD_FIRST_QUERY = 'hawker /2 rent "rent for hawkers"'
_LATER_WORD_FIRST_PHRASE_QUERY = '"rent for hawkers"'
_EITHER_ORDER_HAWKER_QUERY = "hawker /2 rent"
_ORDERED_HAWKER_QUERY = "hawker +2 rent"
_ASTERISK_INSIDE_WORD_QUERY = "A*STAR"
_REFUSED_QUERIES_AND_ERROR_CODES = (
    ("co!", ErrorCode.SEARCH_WILDCARD_ROOT_TOO_SHORT),
    ("law /3", ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND),
    ("law /3 -order", ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND),
    ("law /3 NOT order", ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND),
    ("-(law OR legal) /3 order", ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND),
    ("-(law OR legal) /p order", ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND),
    ("% income NOT w/3 tax", ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND),
    ("house NOT w/5 housing!", ErrorCode.SEARCH_WILDCARD_IN_NEGATED_PROXIMITY),
    ("housing! NOT w/5 policy", ErrorCode.SEARCH_WILDCARD_IN_NEGATED_PROXIMITY),
    ("% housing! /3 policy", ErrorCode.SEARCH_WILDCARD_IN_NEGATED_PROXIMITY),
    ("% housing! /p policy", ErrorCode.SEARCH_WILDCARD_IN_NEGATED_PROXIMITY),
    ("% income /3 tax", ErrorCode.SEARCH_EXCLUDED_WORDS_ONLY),
    ("% income /p tax", ErrorCode.SEARCH_EXCLUDED_WORDS_ONLY),
    (
        "(government OR minister) /25 (policy OR bill)",
        ErrorCode.SEARCH_TOO_MANY_DISTANCE_CHECKS,
    ),
    ("government /25 policy /25 minister", ErrorCode.SEARCH_TOO_MANY_DISTANCE_CHECKS),
)
_PERSON_UNIT_QUERY = "% income /p tax"
_PERSON_UNIT_LEFT_OUT_QUERY = "income tax"
_RUM_GUARD_QUERIES = (
    "housing! OR house",
    "crim! OR crim",
    "crim! /0 law OR crim",
    "con! -con",
    "crim!",
    "crim! /0 law",
    "house NOT w/5 housing!",
    "con NOT w/5 con!",
    "crim! % crim /3 law",
    "crim! % crim /p law",
)
_NEWEST_FIRST_QUERIES = ("crim! OR crim", "house NOT w/5 housing!")
_RANKED_AFTER_FILTERING_QUERIES = ("crim!", "government /3 policy")
_MATCHED_WORDS_QUERY = "negligen!"
_MATCHED_WORDS_ROOT = "negligen"


@pytest.fixture
def session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


def _get_count(session: Session, query: str) -> int:
    return CRUDSpeech(session).get_count_by_query_filtered(
        query=query,
        parliament_number=None,
        date_from=None,
        date_to=None,
        report_type=None,
        membership_ids=None,
        location_name=None,
        excluded_speaker_patterns=(),
        excluded_report_ids=[],
        report_ids=None,
        limit=_COUNT_LIMIT,
        is_planned_for_every_match=False,
        is_index_walked=False,
    )


def _get_page_speech_ids(session: Session, query: str, sort: SearchSort) -> list[int]:
    page = CRUDSpeech(session).get_all_by_query_filtered(
        query=query,
        parliament_number=None,
        date_from=None,
        date_to=None,
        report_type=None,
        membership_ids=None,
        location_name=None,
        excluded_speaker_patterns=(),
        excluded_report_ids=[],
        report_ids=None,
        sort=sort,
        limit=_PAGE_SIZE,
        offset=0,
        is_index_walked=False,
    )
    return [speech.id for speech in page]


def _turn_off_index_scans(session: Session) -> None:
    session.execute(text(_INDEX_SCAN_OFF))
    session.execute(text(_BITMAP_SCAN_OFF))


def _get_total_count(api_client: TestClient, params: dict[str, object]) -> int:
    response = api_client.get(_SEARCH_PATH, params=params)
    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert not body["is_total_capped"]
    return body["total_count"]


def _get_speech_match_count(session: Session, speech_id: int, query: str) -> int:
    statement = (
        select(func.count())
        .select_from(Speech)
        .where(Speech.id == speech_id)
        .where(
            get_match_filter(query, Speech.transcript_tsv, Speech.transcript)  # type: ignore[arg-type]
        )
    )
    return session.exec(statement).one()


def test_help_space_reads_as_and(session: Session) -> None:
    assert _get_count(session, _SPACE_QUERY) == _get_count(session, _AND_QUERY)


def test_help_either_order_spellings_agree(session: Session) -> None:
    either_order_count = _get_count(session, _EITHER_ORDER_QUERY)

    for query in _EITHER_ORDER_SPELLINGS:
        assert _get_count(session, query) == either_order_count


def test_help_ordered_spellings_agree(session: Session) -> None:
    ordered_count = _get_count(session, _ORDERED_QUERY)

    for query in _ORDERED_SPELLINGS:
        assert _get_count(session, query) == ordered_count
    assert ordered_count <= _get_count(session, _EITHER_ORDER_QUERY)
    assert ordered_count > 0


def test_help_near_is_ten_words(session: Session) -> None:
    assert _get_count(session, _NEAR_QUERY) == _get_count(session, _TEN_WORDS_QUERY)


def test_help_sentence_is_twenty_five_words(session: Session) -> None:
    twenty_five_words_count = _get_count(session, _TWENTY_FIVE_WORDS_QUERY)

    for query in _SENTENCE_SPELLINGS:
        assert _get_count(session, query) == twenty_five_words_count


def test_help_ordered_sentence_spellings_agree(session: Session) -> None:
    ordered_twenty_five_words_count = _get_count(
        session, _ORDERED_TWENTY_FIVE_WORDS_QUERY
    )

    for query in _ORDERED_SENTENCE_SPELLINGS:
        assert _get_count(session, query) == ordered_twenty_five_words_count


def test_help_same_paragraph_spellings_read_as_and(session: Session) -> None:
    space_count = _get_count(session, _SPACE_QUERY)

    for query in _SAME_PARAGRAPH_SPELLINGS:
        assert _get_count(session, query) == space_count


def test_help_long_distance_reads_as_same_paragraph(session: Session) -> None:
    assert _get_count(session, _LONG_DISTANCE_QUERY) == _get_count(
        session, _LONG_DISTANCE_AS_AND_QUERY
    )


def test_negated_connector_leaves_out_the_near_word(session: Session) -> None:
    assert _get_count(session, _NEGATED_CONNECTOR_QUERY) == _get_count(
        session, _NEGATED_CONNECTOR_LEFT_QUERY
    ) - _get_count(session, _NEGATED_CONNECTOR_NEAR_QUERY)


def test_exclusion_before_connector_leaves_out_the_unit(session: Session) -> None:
    assert _get_count(session, _EXCLUDED_UNIT_QUERY) == _get_count(
        session, _EXCLUDED_UNIT_KEPT_QUERY
    ) - _get_count(session, _EXCLUDED_UNIT_LEFT_OUT_QUERY)
    assert _get_count(session, _EXCLUDED_UNIT_NOT_QUERY) == _get_count(
        session, _EXCLUDED_UNIT_PERCENT_QUERY
    )


def test_exclusion_before_same_paragraph_connector_leaves_out_the_unit(
    session: Session,
) -> None:
    unit_count = _get_count(session, _SAME_PARAGRAPH_UNIT_QUERY)
    kept_count = _get_count(session, _SAME_PARAGRAPH_UNIT_KEPT_QUERY)

    assert unit_count == kept_count - _get_count(
        session, _SAME_PARAGRAPH_UNIT_LEFT_OUT_QUERY
    )
    for query in _SAME_PARAGRAPH_UNIT_SPELLINGS:
        assert _get_count(session, query) == unit_count
    assert _get_count(session, _MIXED_UNIT_QUERY) == kept_count - _get_count(
        session, _MIXED_UNIT_LEFT_OUT_QUERY
    )
    assert _get_count(session, _SPACE_ENDS_UNIT_QUERY) == _get_count(
        session, _SPACE_ENDS_UNIT_KEPT_QUERY
    ) - _get_count(session, _SPACE_ENDS_UNIT_LEFT_OUT_QUERY)


def test_help_exclusion_spellings_agree(session: Session) -> None:
    exclusion_count = _get_count(session, _EXCLUSION_QUERY)

    for query in _EXCLUSION_SPELLINGS:
        assert _get_count(session, query) == exclusion_count


def test_help_truncation_marks_agree(session: Session) -> None:
    assert _get_count(session, _EXCLAMATION_TRUNCATION_QUERY) == _get_count(
        session, _ASTERISK_TRUNCATION_QUERY
    )


@pytest.mark.parametrize(("wildcard", "printed_form"), _WILDCARD_AND_PRINTED_FORMS)
def test_wildcard_matches_its_printed_forms(
    session: Session, wildcard: str, printed_form: str
) -> None:
    assert _get_count(session, f"{wildcard} {printed_form}") == _get_count(
        session, printed_form
    )


def test_exact_word_mark_reads_as_quotes(session: Session) -> None:
    assert _get_count(session, _EXACT_WORD_MARK_QUERY) == _get_count(
        session, _EXACT_WORD_QUOTED_QUERY
    )


def test_help_marks_inside_quotes_read_as_letters(session: Session) -> None:
    assert _get_count(session, _QUOTED_MARK_QUERY) == _get_count(
        session, _QUOTED_LETTERS_QUERY
    )


@pytest.mark.parametrize(("shorthand", "quoted"), _PROVISION_SHORTHANDS_AND_QUOTES)
def test_help_provision_shorthand_reads_as_today(
    session: Session, shorthand: str, quoted: str
) -> None:
    assert _get_count(session, shorthand) == _get_count(session, quoted)


def test_a_stop_word_operand_drops_with_its_connector(session: Session) -> None:
    assert _get_count(session, _STOP_WORD_OPERAND_QUERY) == _get_count(
        session, _STOP_WORD_OPERAND_KEPT_QUERY
    )


def test_an_ordered_connector_finds_at_most_the_either_order_matches(
    session: Session,
) -> None:
    ordered_count = _get_count(session, _ORDERED_POLICY_QUERY)

    assert ordered_count <= _get_count(session, _EITHER_ORDER_POLICY_QUERY)
    assert ordered_count > 0


def test_a_possessive_is_one_word_for_a_connector(session: Session) -> None:
    assert _get_count(session, _POSSESSIVE_QUERY) == _get_count(
        session, _POSSESSIVE_PHRASE_QUERY
    )


def test_a_wildcard_beside_a_connector_finds_its_printed_form(
    session: Session,
) -> None:
    assert _get_count(session, _WILDCARD_CONNECTOR_QUERY) == _get_count(
        session, _WILDCARD_CONNECTOR_PHRASE_QUERY
    )


def test_an_either_order_connector_finds_the_later_word_first(
    session: Session,
) -> None:
    assert _get_count(session, _LATER_WORD_FIRST_QUERY) == _get_count(
        session, _LATER_WORD_FIRST_PHRASE_QUERY
    )
    speech = session.get(Speech, _RENT_FOR_HAWKERS_SPEECH_ID)
    assert speech is not None
    assert _RENT_FOR_HAWKERS_PHRASE in speech.transcript
    assert (
        _get_speech_match_count(
            session, _RENT_FOR_HAWKERS_SPEECH_ID, _EITHER_ORDER_HAWKER_QUERY
        )
        == 1
    )
    assert (
        _get_speech_match_count(
            session, _RENT_FOR_HAWKERS_SPEECH_ID, _ORDERED_HAWKER_QUERY
        )
        == 0
    )


def test_an_asterisk_inside_a_word_reads_as_today(session: Session) -> None:
    statement = (
        select(func.count())
        .select_from(Speech)
        .where(
            Speech.transcript_tsv.op("@@")(
                func.websearch_to_tsquery(
                    TEXT_SEARCH_CONFIGURATION, _ASTERISK_INSIDE_WORD_QUERY
                )
            )
        )
    )

    assert (
        _get_count(session, _ASTERISK_INSIDE_WORD_QUERY)
        == session.exec(statement).one()
    )


@pytest.mark.parametrize(("query", "error_code"), _REFUSED_QUERIES_AND_ERROR_CODES)
def test_a_refused_query_answers_its_error_code(
    api_client: TestClient, query: str, error_code: ErrorCode
) -> None:
    response = api_client.get(_SEARCH_PATH, params={"q": query})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert response.json()["detail"]["error_code"] == error_code.value


@pytest.mark.parametrize(
    "params",
    [
        {"q": "(government OR minister) /25 policy"},
        {"q": "% income /3 tax", "person_id": _LEE_KUAN_YEW_PERSON_ID},
    ],
)
def test_an_accepted_query_answers_its_matches(
    api_client: TestClient, params: dict[str, object]
) -> None:
    response = api_client.get(_SEARCH_PATH, params=params)

    assert response.status_code == status.HTTP_200_OK


def test_a_left_out_unit_with_a_person_leaves_out_its_paragraphs(
    api_client: TestClient,
) -> None:
    person_filter: dict[str, object] = {
        "person_id": _LEE_KUAN_YEW_PERSON_ID,
        "parliament_number": _LEE_KUAN_YEW_PARLIAMENT_NUMBER,
    }
    filter_count = _get_total_count(api_client, person_filter)
    left_out_count = _get_total_count(
        api_client, {"q": _PERSON_UNIT_LEFT_OUT_QUERY, **person_filter}
    )
    unit_count = _get_total_count(
        api_client, {"q": _PERSON_UNIT_QUERY, **person_filter}
    )

    assert unit_count == filter_count - left_out_count


@pytest.mark.parametrize("query", _RUM_GUARD_QUERIES)
def test_the_rum_guard_counts_what_a_scan_counts(session: Session, query: str) -> None:
    index_count = _get_count(session, query)
    # NOTE: with index and bitmap scans off the second count is a sequential scan, which the rum fault cannot reach
    _turn_off_index_scans(session)

    assert index_count == _get_count(session, query)


@pytest.mark.parametrize("query", _NEWEST_FIRST_QUERIES)
def test_the_rum_guard_lists_newest_first_what_a_scan_lists(
    session: Session, query: str
) -> None:
    index_speech_ids = _get_page_speech_ids(session, query, SearchSort.DATE)
    _turn_off_index_scans(session)

    assert index_speech_ids == _get_page_speech_ids(session, query, SearchSort.DATE)


@pytest.mark.parametrize("query", _RANKED_AFTER_FILTERING_QUERIES)
def test_a_wildcard_or_distance_search_is_ranked_after_filtering(
    session: Session, query: str
) -> None:
    matches = (
        select(Speech.id, Speech.transcript_tsv, Speech.sitting_date)
        .where(
            get_match_filter(query, Speech.transcript_tsv, Speech.transcript)  # type: ignore[arg-type]
        )
        .offset(0)
        .subquery()
    )
    statement = (
        select(matches.c.id)
        .order_by(
            matches.c.transcript_tsv.op("<=>", return_type=Float)(
                get_rank_tsquery(query)
            ),
            matches.c.sitting_date.desc(),
            matches.c.id,
        )
        .limit(_PAGE_SIZE)
    )

    assert _get_page_speech_ids(session, query, SearchSort.RELEVANCE) == list(
        session.exec(statement).all()
    )


def test_matched_words_list_the_printed_forms_of_a_wildcard(
    api_client: TestClient,
) -> None:
    search_response = api_client.get(_SEARCH_PATH, params={"q": _MATCHED_WORDS_QUERY})
    assert search_response.status_code == status.HTTP_200_OK
    report_slug = search_response.json()["results"][0]["report_slug"]

    response = api_client.get(
        f"/reports/{report_slug}/matched-words", params={"q": _MATCHED_WORDS_QUERY}
    )

    assert response.status_code == status.HTTP_200_OK
    words = response.json()["words"]
    assert words
    for word in words:
        assert word.lower().startswith(_MATCHED_WORDS_ROOT)
