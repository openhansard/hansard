from datetime import date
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


_SITTING_DATE_BEFORE = date(1965, 12, 8)
_SITTING_DATE_FILTER = "to_date(sitting.sitting_date, 'DD-MM-YYYY') < '1965-12-08'"


def test_the_attendance_rows_before_a_sitting_date_come_in_sitting_date_order() -> None:
    compiled_statement = _get_compiled_statement(
        lambda session: CRUDAttendance(
            session
        ).get_all_by_membership_ids_and_sitting_date_before(
            list(_MEMBERSHIP_IDS), _SITTING_DATE_BEFORE
        )
    )

    assert "attendance.speaker_id IN (1, 2)" in compiled_statement
    assert _SITTING_DATE_FILTER in compiled_statement
    assert (
        "ORDER BY to_date(sitting.sitting_date, 'DD-MM-YYYY'), attendance.id"
        in compiled_statement
    )


def test_the_sitting_dates_before_a_sitting_date_are_read_once_for_each_sitting() -> (
    None
):
    compiled_statement = _get_compiled_statement(
        lambda session: CRUDAttendance(
            session
        ).get_sitting_id_to_sitting_date_by_membership_ids_and_sitting_date_before(
            list(_MEMBERSHIP_IDS), _SITTING_DATE_BEFORE
        )
    )

    assert "SELECT DISTINCT sitting.id" in compiled_statement
    assert "attendance.speaker_id IN (1, 2)" in compiled_statement
    assert _SITTING_DATE_FILTER in compiled_statement


def test_the_seat_names_of_a_membership_come_from_its_own_parliament_only() -> None:
    compiled_statement = _get_compiled_statement(
        lambda session: CRUDAttendance(
            session
        ).get_membership_id_to_location_names_by_membership_ids_in_own_parliament(
            list(_MEMBERSHIP_IDS)
        )
    )

    assert _OWN_PARLIAMENT_JOIN in compiled_statement
    assert "attendance.location_name IS NOT NULL" in compiled_statement
    assert (
        "GROUP BY attendance.speaker_id, attendance.location_name" in compiled_statement
    )
    assert "ORDER BY attendance.speaker_id, attendance.location_name" in (
        compiled_statement
    )
