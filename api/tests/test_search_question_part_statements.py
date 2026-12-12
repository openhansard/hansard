from typing import Any, Callable, Optional, cast

from sqlalchemy.dialects import postgresql
from sqlalchemy.sql.expression import ClauseElement
from sqlmodel import Session

from crud.report_search import CRUDReportSearch
from crud.speech import CRUDSpeech
from enums import ParticipantRole, SearchSort
from utils.search_query import get_report_search_groups

_FOLLOW_UP_ROLES = (ParticipantRole.ASKER_FOLLOW_UP, ParticipantRole.SUPPLEMENTARY)
_ANSWER_ROLES = (ParticipantRole.ANSWERER,)
_PAGE_SIZE = 20
_COUNT_LIMIT = 1_001
_MAX_PREFILTER_COMBINATION_COUNT = 70
_WEBSEARCH_QUERY_TO_TSQUERY_TEXT = {"housing": "'hous'"}


class _EmptyResult:
    def all(self) -> list[Any]:
        return []

    def one(self) -> int:
        return 0


class _RecordingSession:
    def __init__(self):
        self.statements: list[ClauseElement] = []

    def exec(self, statement: ClauseElement) -> _EmptyResult:
        self.statements.append(statement)
        return _EmptyResult()


def _get_compiled_statement(call: Callable[[Session], object]) -> str:
    recording_session = _RecordingSession()
    call(cast(Session, recording_session))
    return str(
        recording_session.statements[0].compile(
            dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
        )
    )


def _get_word_search_statement(
    participant_roles: Optional[tuple[ParticipantRole, ...]],
) -> str:
    return _get_compiled_statement(
        lambda session: CRUDSpeech(session).get_all_by_query_filtered(
            query="housing",
            parliament_number=None,
            date_from=None,
            date_to=None,
            report_type=None,
            membership_ids=None,
            location_name=None,
            excluded_speaker_patterns=(),
            excluded_report_ids=[],
            report_ids=None,
            participant_roles=participant_roles,
            sort=SearchSort.DATE,
            limit=_PAGE_SIZE,
            offset=0,
        )
    )


def test_a_question_part_keeps_the_paragraphs_whose_latest_role_is_in_the_part() -> (
    None
):
    statement = _get_word_search_statement(_FOLLOW_UP_ROLES)

    assert (
        "EXISTS (SELECT report_participant.id \nFROM report_participant \n"
        "WHERE report_participant.report_id = speech.report_id "
        "AND report_participant.speaker_id = speech.speaker_id "
        "AND report_participant.first_ordinal <= speech.ordinal "
        "AND report_participant.role IN ('ASKER_FOLLOW_UP', 'SUPPLEMENTARY') "
        "AND NOT (EXISTS (SELECT report_participant_1.id \n"
        "FROM report_participant AS report_participant_1 \n"
        "WHERE report_participant_1.report_id = report_participant.report_id "
        "AND report_participant_1.speaker_id = report_participant.speaker_id "
        "AND report_participant_1.first_ordinal <= speech.ordinal "
        "AND (report_participant_1.first_ordinal > report_participant.first_ordinal "
        "OR report_participant_1.first_ordinal = report_participant.first_ordinal "
        "AND report_participant_1.ordinal > report_participant.ordinal))))"
    ) in statement
    assert "FROM speech, report_participant" not in statement


def test_no_question_part_reads_no_participant_rows() -> None:
    statement = _get_word_search_statement(None)

    assert "report_participant" not in statement


def test_report_matches_with_a_question_part_count_words_only_in_its_paragraphs() -> (
    None
):
    statement = _get_compiled_statement(
        lambda session: CRUDReportSearch(
            session
        ).get_count_by_report_search_groups_filtered(
            report_search_groups=get_report_search_groups(
                "housing", _WEBSEARCH_QUERY_TO_TSQUERY_TEXT
            ),
            parliament_number=None,
            date_from=None,
            date_to=None,
            report_type=None,
            membership_ids=None,
            participant_roles=_ANSWER_ROLES,
            excluded_report_ids=[],
            report_ids=None,
            max_prefilter_combination_count=_MAX_PREFILTER_COMBINATION_COUNT,
            limit=_COUNT_LIMIT,
        )
    )

    assert "report_participant.first_ordinal <= speech.ordinal" in statement
    assert "report_participant.first_ordinal <= speech_1.ordinal" in statement
    assert "tsvector_agg" in statement
