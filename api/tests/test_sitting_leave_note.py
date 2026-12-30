from datetime import date, datetime
from typing import Any, Optional

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from database.attendance import Attendance
from database.attendance_office import AttendanceOffice
from database.leave_period import LeavePeriod
from database.leave_period_printing import LeavePeriodPrinting
from database.office_printed_range import OfficePrintedRange
from database.person import Person
from database.report import Report
from database.sitting import Sitting
from enums import LeaveEntryFormat, LeaveNameSource
from main import app
from services import sitting as sitting_service
from settings import settings

_SITTING_PATH = "/sittings/2026-11-04"
_SITTING_DATE = date(2026, 11, 4)
_GATE_SETTING_NAME = "is_leave_endpoints_enabled"
_PRESENT_MEMBERSHIP_ID = 1
_ABSENT_MEMBERSHIP_ID = 2
_ABSENT_NAME = "Absent Member"
_START_TIME = "10:30 AM"


class _FakeSitting:
    def __init__(self, session: Session):
        pass

    def get_by_sitting_date(self, sitting_date_text: str) -> Sitting:
        return Sitting(
            id=1,
            session_no=1,
            sitting_date=sitting_date_text,
            start_time_str=_START_TIME,
        )


class _FakeReport:
    def __init__(self, session: Session):
        pass

    def get_all_by_sitting_date(self, sitting_date: datetime) -> list[Report]:
        return [
            Report(
                id=1,
                volume_number=96,
                parliament_number=15,
                sitting_number=40,
                sitting_date=sitting_date,
                speech_number=1,
                title="SUPPLY BILL",
                report_id="report-1",
                report_type="BILL",
                report_version="1",
            )
        ]

    def get_all_ids_with_text_by_ids(self, report_ids: list[int]) -> list[int]:
        return []

    def get_previous_sitting_date(self, sitting_date: datetime) -> None:
        return None

    def get_next_sitting_date(self, sitting_date: datetime) -> None:
        return None


class _FakeDivision:
    def __init__(self, session: Session):
        pass

    def get_sprs_report_id_to_count_by_sprs_report_ids(
        self, sprs_report_ids: list[str]
    ) -> dict[str, int]:
        return {}


class _FakeOfficePrintedRange:
    def __init__(self, session: Session):
        pass

    def get_all_by_membership_ids_and_sitting_date_in_range(
        self, membership_ids: list[int], sitting_date: date
    ) -> list[OfficePrintedRange]:
        return []


class _FakeAttendanceOffice:
    def __init__(self, session: Session):
        pass

    def get_all_by_attendance_ids(
        self, attendance_ids: list[int]
    ) -> list[AttendanceOffice]:
        return []


class _FakeLeaveTableRead:
    def __init__(self, session: Session):
        raise AssertionError


def _get_membership_id_to_person(
    membership_ids: list[int], session: Session
) -> dict[int, Person]:
    return {}


def _get_printing(
    printing_id: int,
    sitting_date: date,
    ordinal: int,
    leave_period_id: int,
    membership_id: int,
) -> LeavePeriodPrinting:
    return LeavePeriodPrinting(
        id=printing_id,
        ordinal=ordinal,
        sitting_date=sitting_date,
        entry_format=LeaveEntryFormat.STRUCTURED_LIST,
        name_source=LeaveNameSource.PRINTED,
        leave_period_id=leave_period_id,
        speaker_id=membership_id,
    )


def _set_sitting_reads(
    monkeypatch: pytest.MonkeyPatch,
    last_present_sitting_date: Optional[date],
) -> None:
    class FakeAttendance:
        def __init__(self, session: Session):
            pass

        def get_all_by_sitting_id(self, sitting_id: int) -> list[Attendance]:
            return [
                Attendance(
                    id=1,
                    speaker_name="Present Member",
                    is_present=True,
                    sitting_id=sitting_id,
                    speaker_id=_PRESENT_MEMBERSHIP_ID,
                ),
                Attendance(
                    id=2,
                    speaker_name=_ABSENT_NAME,
                    is_present=False,
                    sitting_id=sitting_id,
                    speaker_id=_ABSENT_MEMBERSHIP_ID,
                ),
            ]

        def get_membership_id_to_last_sitting_date_by_membership_ids_and_is_present_before_sitting_date(
            self, membership_ids: list[int], is_present: bool, sitting_date: date
        ) -> dict[int, date]:
            if last_present_sitting_date is None:
                return {}
            return {
                membership_id: last_present_sitting_date
                for membership_id in membership_ids
            }

    monkeypatch.setattr(sitting_service, "CRUDSitting", _FakeSitting)
    monkeypatch.setattr(sitting_service, "CRUDReport", _FakeReport)
    monkeypatch.setattr(sitting_service, "CRUDDivision", _FakeDivision)
    monkeypatch.setattr(sitting_service, "CRUDAttendance", FakeAttendance)
    monkeypatch.setattr(
        sitting_service, "CRUDOfficePrintedRange", _FakeOfficePrintedRange
    )
    monkeypatch.setattr(sitting_service, "CRUDAttendanceOffice", _FakeAttendanceOffice)
    monkeypatch.setattr(
        sitting_service, "get_membership_id_to_person", _get_membership_id_to_person
    )


def _set_leave_reads(
    monkeypatch: pytest.MonkeyPatch,
    own_printing_count: int,
    printings: list[LeavePeriodPrinting],
    leave_periods: list[LeavePeriod],
) -> None:
    class FakeLeavePeriodPrinting:
        def __init__(self, session: Session):
            pass

        def get_count_by_sitting_date(self, sitting_date: date) -> int:
            return own_printing_count

        def get_all_by_membership_ids(
            self, membership_ids: list[int]
        ) -> list[LeavePeriodPrinting]:
            return [
                printing
                for printing in printings
                if printing.speaker_id in membership_ids
            ]

    class FakeLeavePeriod:
        def __init__(self, session: Session):
            pass

        def get_by_ids(self, leave_period_ids: list[int]) -> list[LeavePeriod]:
            return [
                leave_period
                for leave_period in leave_periods
                if leave_period.id in leave_period_ids
            ]

    monkeypatch.setattr(
        sitting_service, "CRUDLeavePeriodPrinting", FakeLeavePeriodPrinting
    )
    monkeypatch.setattr(sitting_service, "CRUDLeavePeriod", FakeLeavePeriod)


def _get_name_to_leave_note() -> dict[str, Optional[dict[str, Any]]]:
    response = TestClient(app).get(_SITTING_PATH)
    return {
        attendance["name"]: attendance["leave_note"]
        for attendance in response.json()["attendance"]
    }


def test_a_sitting_gives_its_start_time_as_parliament_writes_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, False)
    _set_sitting_reads(monkeypatch, None)

    response = TestClient(app).get(_SITTING_PATH)

    assert response.json()["start_time"] == _START_TIME


def test_no_leave_table_is_read_and_every_note_is_null_while_the_setting_is_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, False)
    _set_sitting_reads(monkeypatch, None)
    monkeypatch.setattr(sitting_service, "CRUDLeavePeriodPrinting", _FakeLeaveTableRead)
    monkeypatch.setattr(sitting_service, "CRUDLeavePeriod", _FakeLeaveTableRead)

    name_to_leave_note = _get_name_to_leave_note()

    assert name_to_leave_note == {"Present Member": None, _ABSENT_NAME: None}


def test_an_absent_member_gets_the_note_of_this_sittings_own_printing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, True)
    _set_sitting_reads(monkeypatch, None)
    _set_leave_reads(
        monkeypatch,
        2,
        [
            _get_printing(1, date(2026, 11, 3), 1, 10, _ABSENT_MEMBERSHIP_ID),
            _get_printing(2, _SITTING_DATE, 4, 10, _ABSENT_MEMBERSHIP_ID),
            _get_printing(3, _SITTING_DATE, 1, 11, _PRESENT_MEMBERSHIP_ID),
        ],
        [
            LeavePeriod(
                id=10, start_date=date(2026, 11, 1), end_date=date(2026, 11, 5)
            ),
            LeavePeriod(id=11, start_date=_SITTING_DATE, end_date=_SITTING_DATE),
        ],
    )

    name_to_leave_note = _get_name_to_leave_note()

    assert name_to_leave_note == {
        "Present Member": None,
        _ABSENT_NAME: {
            "printing_sitting_date": None,
            "start_date": "2026-11-01",
            "end_date": "2026-11-05",
            "end_text": None,
        },
    }


def test_a_note_printed_at_an_earlier_sitting_names_that_sitting(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, True)
    _set_sitting_reads(monkeypatch, None)
    _set_leave_reads(
        monkeypatch,
        1,
        [
            _get_printing(1, date(2026, 11, 10), 1, 10, _ABSENT_MEMBERSHIP_ID),
            _get_printing(2, date(2026, 10, 7), 3, 10, _ABSENT_MEMBERSHIP_ID),
            _get_printing(3, date(2026, 11, 3), 2, 10, _ABSENT_MEMBERSHIP_ID),
        ],
        [LeavePeriod(id=10, start_date=date(2026, 11, 1), end_date=None)],
    )

    name_to_leave_note = _get_name_to_leave_note()

    assert name_to_leave_note[_ABSENT_NAME] == {
        "printing_sitting_date": "2026-11-03",
        "start_date": "2026-11-01",
        "end_date": None,
        "end_text": None,
    }


@pytest.mark.parametrize(
    ("last_present_sitting_date", "is_noted"),
    ((None, True), (date(2023, 8, 1), True), (date(2023, 9, 18), False)),
)
def test_an_open_ended_grant_ends_at_the_members_next_present_sitting(
    last_present_sitting_date: Optional[date],
    is_noted: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, True)
    _set_sitting_reads(monkeypatch, last_present_sitting_date)
    _set_leave_reads(
        monkeypatch,
        1,
        [_get_printing(1, date(2023, 8, 12), 1, 10, _ABSENT_MEMBERSHIP_ID)],
        [
            LeavePeriod(
                id=10,
                start_date=date(2023, 8, 12),
                end_date=None,
                end_text="Till further notice",
            )
        ],
    )

    name_to_leave_note = _get_name_to_leave_note()

    assert (name_to_leave_note[_ABSENT_NAME] is not None) is is_noted


def test_an_undated_period_with_no_end_wording_gives_no_note(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, True)
    _set_sitting_reads(monkeypatch, None)
    _set_leave_reads(
        monkeypatch,
        1,
        [_get_printing(1, date(2026, 10, 7), 1, 10, _ABSENT_MEMBERSHIP_ID)],
        [LeavePeriod(id=10, start_date=None, end_date=None, end_text=None)],
    )

    name_to_leave_note = _get_name_to_leave_note()

    assert name_to_leave_note[_ABSENT_NAME] is None


def test_a_sitting_with_no_printing_of_its_own_gives_no_note(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, True)
    _set_sitting_reads(monkeypatch, None)
    _set_leave_reads(
        monkeypatch,
        0,
        [_get_printing(1, date(2026, 11, 3), 1, 10, _ABSENT_MEMBERSHIP_ID)],
        [LeavePeriod(id=10, start_date=date(2026, 11, 1), end_date=date(2026, 11, 5))],
    )

    name_to_leave_note = _get_name_to_leave_note()

    assert name_to_leave_note[_ABSENT_NAME] is None


@pytest.mark.parametrize(
    ("last_present_sitting_date", "is_noted"),
    ((date(2026, 10, 1), True), (date(2026, 10, 20), False)),
)
def test_a_grant_with_no_stored_start_starts_at_its_earliest_printing(
    last_present_sitting_date: date,
    is_noted: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, True)
    _set_sitting_reads(monkeypatch, last_present_sitting_date)
    _set_leave_reads(
        monkeypatch,
        1,
        [
            _get_printing(1, date(2026, 11, 3), 1, 10, _ABSENT_MEMBERSHIP_ID),
            _get_printing(2, date(2026, 10, 7), 1, 10, _ABSENT_MEMBERSHIP_ID),
        ],
        [
            LeavePeriod(
                id=10, start_date=None, end_date=None, end_text="Till further notice"
            )
        ],
    )

    name_to_leave_note = _get_name_to_leave_note()

    assert (name_to_leave_note[_ABSENT_NAME] is not None) is is_noted
