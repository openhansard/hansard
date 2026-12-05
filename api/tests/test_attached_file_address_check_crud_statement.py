from typing import Any, cast

from sqlalchemy.dialects import postgresql
from sqlalchemy.sql.expression import ClauseElement
from sqlmodel import Session

from crud.attached_file_address_check import CRUDAttachedFileAddressCheck


class _Result:
    def all(self) -> list[Any]:
        return []


class _RecordingSession:
    def __init__(self):
        self.statements: list[ClauseElement] = []

    def exec(self, statement: ClauseElement) -> _Result:
        self.statements.append(statement)
        return _Result()


def test_the_latest_check_of_each_address_is_selected_with_distinct_on() -> None:
    recording_session = _RecordingSession()

    CRUDAttachedFileAddressCheck(
        cast(Session, recording_session)
    ).get_all_latest_by_download_values(["a.pdf", "b.pdf"])

    statement = str(
        recording_session.statements[0].compile(
            dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
        )
    )
    assert (
        "SELECT DISTINCT ON (attached_file_address_check.download_value)" in statement
    )
    assert (
        "attached_file_address_check.download_value IN ('a.pdf', 'b.pdf')" in statement
    )
    assert statement.endswith(
        "ORDER BY attached_file_address_check.download_value, "
        "attached_file_address_check.checked_at DESC"
    )
