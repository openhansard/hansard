from datetime import date
from typing import Optional

import pytest
from sqlmodel import Session

from database.party_affiliation import PartyAffiliation
from database.person import Person
from database.person_name_spelling import PersonNameSpelling
from database.report import Report
from database.speaker import Speaker
from services import person as person_service

_PERSON_ID = 140
_TENTH_MEMBERSHIP_ID = 1
_ELEVENTH_MEMBERSHIP_ID = 2
_NINTH_MEMBERSHIP_ID = 3


def _get_membership(membership_id: int, parliament_number: int) -> Speaker:
    return Speaker(
        id=membership_id,
        name="Chiam See Tong",
        party="Singapore Democratic Alliance",
        parliament_number=parliament_number,
        is_legislative_assembly=False,
        is_member=True,
        person_id=_PERSON_ID,
    )


class _FakePerson:
    def __init__(self, session: Session):
        pass

    def get(self, person_id: int) -> Optional[Person]:
        return Person(id=person_id, canonical_name="Chiam See Tong")


class _FakeMembership:
    def __init__(self, session: Session):
        pass

    def get_all_by_person_id(self, person_id: int) -> list[Speaker]:
        return [
            _get_membership(_NINTH_MEMBERSHIP_ID, 9),
            _get_membership(_TENTH_MEMBERSHIP_ID, 10),
            _get_membership(_ELEVENTH_MEMBERSHIP_ID, 11),
        ]


class _FakeAttendance:
    def __init__(self, session: Session):
        pass

    def get_membership_id_to_location_names_by_membership_ids(
        self, membership_ids: list[int]
    ) -> dict[int, list[str]]:
        return {}

    def get_parliament_number_to_count_by_membership_ids_and_is_present(
        self, membership_ids: list[int], is_present: bool
    ) -> dict[int, int]:
        return {}

    def get_membership_id_to_first_sitting_date_by_membership_ids_in_own_parliament(
        self, membership_ids: list[int]
    ) -> dict[int, date]:
        return {
            _TENTH_MEMBERSHIP_ID: date(2002, 3, 25),
            _ELEVENTH_MEMBERSHIP_ID: date(2006, 11, 2),
        }

    def get_membership_id_to_last_sitting_date_by_membership_ids_in_own_parliament(
        self, membership_ids: list[int]
    ) -> dict[int, date]:
        return {
            _TENTH_MEMBERSHIP_ID: date(2006, 4, 3),
            _ELEVENTH_MEMBERSHIP_ID: date(2011, 4, 11),
        }

    def get_membership_id_to_count_by_membership_ids_and_is_present_in_own_parliament(
        self, membership_ids: list[int], is_present: bool
    ) -> dict[int, int]:
        if is_present:
            return {_TENTH_MEMBERSHIP_ID: 127, _ELEVENTH_MEMBERSHIP_ID: 112}
        return {_TENTH_MEMBERSHIP_ID: 8, _ELEVENTH_MEMBERSHIP_ID: 15}

    def get_all_membership_ids_at_max_sitting_date(self) -> list[int]:
        return []


class _FakePartyAffiliation:
    def __init__(self, session: Session):
        pass

    def get_all_by_membership_ids(
        self, membership_ids: list[int]
    ) -> list[PartyAffiliation]:
        return []


class _FakePersonNameSpelling:
    def __init__(self, session: Session):
        pass

    def get_all_by_person_ids(self, person_ids: list[int]) -> list[PersonNameSpelling]:
        return []


class _FakeReport:
    def __init__(self, session: Session):
        pass

    def get_by_ids(self, report_ids: list[int]) -> list[Report]:
        return []

    def get_id_to_parliament_number_by_ids(
        self, report_ids: list[int]
    ) -> dict[int, int]:
        return {}


class _FakeSpeech:
    def __init__(self, session: Session):
        pass

    def get_report_id_to_speech_count_by_membership_ids(
        self, membership_ids: list[int]
    ) -> dict[int, int]:
        return {}


class _FakeReportAsker:
    def __init__(self, session: Session):
        pass

    def get_all_report_ids_by_membership_ids(
        self, membership_ids: list[int]
    ) -> list[int]:
        return []


@pytest.fixture(autouse=True)
def _stub_reads(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(person_service, "CRUDPerson", _FakePerson)
    monkeypatch.setattr(person_service, "CRUDMembership", _FakeMembership)
    monkeypatch.setattr(person_service, "CRUDAttendance", _FakeAttendance)
    monkeypatch.setattr(person_service, "CRUDPartyAffiliation", _FakePartyAffiliation)
    monkeypatch.setattr(
        person_service, "CRUDPersonNameSpelling", _FakePersonNameSpelling
    )
    monkeypatch.setattr(person_service, "CRUDReport", _FakeReport)
    monkeypatch.setattr(person_service, "CRUDSpeech", _FakeSpeech)
    monkeypatch.setattr(person_service, "CRUDReportAsker", _FakeReportAsker)


def test_a_person_membership_carries_its_own_parliament_attendance() -> None:
    person = person_service.get_person(_PERSON_ID, Session())

    assert [
        (
            membership.parliament_number,
            membership.first_sitting_date,
            membership.last_sitting_date,
            membership.present_count,
            membership.absent_count,
        )
        for membership in person.memberships
    ] == [
        (9, None, None, 0, 0),
        (10, date(2002, 3, 25), date(2006, 4, 3), 127, 8),
        (11, date(2006, 11, 2), date(2011, 4, 11), 112, 15),
    ]
