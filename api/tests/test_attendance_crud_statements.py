from typing import Any, Callable, cast

import pytest
from sqlalchemy.dialects import postgresql
from sqlalchemy.sql.expression import ClauseElement
from sqlmodel import Session

from crud.attendance import CRUDAttendance

_MEMBERSHIP_IDS = (1, 2)
_OWN_PARLIAMENT_JOIN = "ON anon_1.parliament_number = speaker.parliament_number"


class _EmptyResult:
    def all(self) -> list[Any]:
        return []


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
            dialect=postgresql.dialect(),
            compile_kwargs={"literal_binds": True},
        )
    )


_OWN_PARLIAMENT_CALLS = (
    pytest.param(
        lambda session: CRUDAttendance(
            session
        ).get_membership_id_to_first_sitting_date_by_membership_ids_in_own_parliament(
            list(_MEMBERSHIP_IDS)
        ),
        "min(to_date(sitting.sitting_date",
        id="first sitting date",
    ),
    pytest.param(
        lambda session: CRUDAttendance(
            session
        ).get_membership_id_to_last_sitting_date_by_membership_ids_in_own_parliament(
            list(_MEMBERSHIP_IDS)
        ),
        "max(to_date(sitting.sitting_date",
        id="last sitting date",
    ),
    pytest.param(
        lambda session: CRUDAttendance(
            session
        ).get_membership_id_to_count_by_membership_ids_and_is_present_in_own_parliament(
            list(_MEMBERSHIP_IDS), True
        ),
        "attendance.is_present IS true",
        id="present count",
    ),
    pytest.param(
        lambda session: CRUDAttendance(
            session
        ).get_membership_id_to_count_by_membership_ids_and_is_present_in_own_parliament(
            list(_MEMBERSHIP_IDS), False
        ),
        "attendance.is_present IS false",
        id="absent count",
    ),
)


@pytest.mark.parametrize("call, expected_clause", _OWN_PARLIAMENT_CALLS)
def test_an_attendance_read_keeps_only_sittings_of_the_membership_own_parliament(
    call: Callable[[Session], object], expected_clause: str
) -> None:
    compiled_statement = _get_compiled_statement(call)

    assert _OWN_PARLIAMENT_JOIN in compiled_statement
    assert "attendance.speaker_id IN (1, 2)" in compiled_statement
    assert "GROUP BY attendance.speaker_id" in compiled_statement
    assert expected_clause in compiled_statement
