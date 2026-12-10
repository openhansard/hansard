from typing import Any, Callable, cast

from sqlalchemy.dialects import postgresql
from sqlalchemy.sql.expression import ClauseElement
from sqlmodel import Session

from crud.report_asker import CRUDReportAsker

_MEMBERSHIP_IDS = (1, 2)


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
            dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
        )
    )


def test_the_asked_list_skips_a_credit_that_has_a_repeat_row() -> None:
    statement = _get_compiled_statement(
        lambda session: CRUDReportAsker(session).get_all_report_ids_by_membership_ids(
            list(_MEMBERSHIP_IDS)
        )
    )

    assert "report_asker.speaker_id IN (1, 2)" in statement
    assert (
        "NOT (EXISTS (SELECT * \nFROM report_asker_repeat \n"
        "WHERE report_asker_repeat.report_asker_id = report_asker.id))"
    ) in statement
