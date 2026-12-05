from datetime import date
from typing import Any, Optional

import pytest
from sqlmodel import Session

from database.division import Division
from database.division_vote import DivisionVote
from database.minutes import Minutes
from database.minutes_division import MinutesDivision
from database.person import Person
from enums import (
    DivisionCountSource,
    DivisionListStatus,
    DivisionQuestionSource,
    DivisionVoteChoice,
    DivisionVoteListSource,
    MinutesDivisionPairing,
    MinutesStatus,
)
from services import report as report_service

_REPORT_ID = "report#"
_COUNT_LINE_ORDINAL = 12
_MINUTES_FILE_URL = "https://example.test/minutes.pdf"
_MINUTES_SITTING_DATE = date(2025, 2, 4)
_BOTH_LISTS_DIVISION_ID = 3
_MINUTES_ONLY_DIVISION_ID = 2
_HANSARD_ONLY_DIVISION_ID = 1
_NO_VOTES_DIVISION_ID = 4
_NO_ORDINAL_DIVISION_ID = 5
_LINKED_MEMBERSHIP_ID = 40
_SITTING_DATE = date(2025, 2, 4)
_SITTING_DATE_TEXT = "4-2-2025"
_LINKED_SEAT = "Bishan-Toa Payoh GRC"


def _get_division(division_id: int, speech_ordinal: Optional[int]) -> Division:
    return Division(
        id=division_id,
        sitting_date=date(2025, 2, 4),
        parliament_number=15,
        speech_ordinal=speech_ordinal,
        count_source=DivisionCountSource.PRINTED_LINE,
        printed_counts="Ayes, 2",
        list_status=DivisionListStatus.STORED,
        sprs_report_id=_REPORT_ID,
        question_source=DivisionQuestionSource.NOT_READ,
    )


def _get_vote(
    vote_id: int,
    division_id: int,
    list_source: DivisionVoteListSource,
    vote_choice: DivisionVoteChoice,
    speaker_id: Optional[int],
) -> DivisionVote:
    return DivisionVote(
        id=vote_id,
        ordinal=vote_id,
        printed_name=f"printed {vote_id}",
        vote_choice=vote_choice,
        list_source=list_source,
        party=None if speaker_id is None else "PAP",
        is_party_uncertain=False,
        division_id=division_id,
        speaker_id=speaker_id,
    )


class _FakeCRUDDivision:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_sprs_report_id(self, sprs_report_id: str) -> list[Division]:
        assert sprs_report_id == _REPORT_ID
        return [
            _get_division(_HANSARD_ONLY_DIVISION_ID, _COUNT_LINE_ORDINAL),
            _get_division(_MINUTES_ONLY_DIVISION_ID, _COUNT_LINE_ORDINAL + 10),
            _get_division(_BOTH_LISTS_DIVISION_ID, _COUNT_LINE_ORDINAL + 20),
            _get_division(_NO_VOTES_DIVISION_ID, _COUNT_LINE_ORDINAL + 30),
            _get_division(_NO_ORDINAL_DIVISION_ID, None),
        ]


class _FakeCRUDDivisionVote:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_division_ids(self, division_ids: list[int]) -> list[DivisionVote]:
        assert sorted(division_ids) == [1, 2, 3, 4]
        hansard = DivisionVoteListSource.HANSARD
        minutes = DivisionVoteListSource.MINUTES
        return [
            _get_vote(
                1,
                _HANSARD_ONLY_DIVISION_ID,
                hansard,
                DivisionVoteChoice.AYE,
                _LINKED_MEMBERSHIP_ID,
            ),
            _get_vote(
                2, _HANSARD_ONLY_DIVISION_ID, hansard, DivisionVoteChoice.NO, None
            ),
            _get_vote(
                3, _HANSARD_ONLY_DIVISION_ID, hansard, DivisionVoteChoice.ABSENT, None
            ),
            _get_vote(
                4, _MINUTES_ONLY_DIVISION_ID, minutes, DivisionVoteChoice.AYE, None
            ),
            _get_vote(
                5, _BOTH_LISTS_DIVISION_ID, minutes, DivisionVoteChoice.AYE, None
            ),
            _get_vote(6, _BOTH_LISTS_DIVISION_ID, hansard, DivisionVoteChoice.NO, None),
            _get_vote(
                7, _NO_ORDINAL_DIVISION_ID, hansard, DivisionVoteChoice.AYE, None
            ),
        ]


class _FakeCRUDMinutesDivision:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_division_ids(self, division_ids: list[int]) -> list[MinutesDivision]:
        return [
            MinutesDivision(
                id=division_id,
                ordinal=1,
                printed_counts="Ayes, 2",
                list_status=DivisionListStatus.STORED,
                pairing=MinutesDivisionPairing.PAIRED,
                minutes_id=9,
                division_id=division_id,
            )
            for division_id in division_ids
        ]


class _FakeCRUDMinutes:
    def __init__(self, session: Session):
        self.session = session

    def get_by_ids(self, minutes_ids: list[int]) -> list[Minutes]:
        return [
            Minutes(
                id=minutes_id,
                sitting_date=_MINUTES_SITTING_DATE,
                file_url=_MINUTES_FILE_URL,
                status=MinutesStatus.TEXT_STORED,
            )
            for minutes_id in minutes_ids
        ]


class _FakeCRUDAttendance:
    def __init__(self, session: Session):
        self.session = session

    def get_membership_id_to_location_name_by_sitting_date(
        self, sitting_date_text: str
    ) -> dict[int, str]:
        assert sitting_date_text == _SITTING_DATE_TEXT
        return {_LINKED_MEMBERSHIP_ID: _LINKED_SEAT}


class _FakeCRUDAttendanceWithoutLinkedMember:
    def __init__(self, session: Session):
        self.session = session

    def get_membership_id_to_location_name_by_sitting_date(
        self, sitting_date_text: str
    ) -> dict[int, str]:
        return {}


@pytest.fixture(autouse=True)
def _fake_reads(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(report_service, "CRUDDivision", _FakeCRUDDivision)
    monkeypatch.setattr(report_service, "CRUDDivisionVote", _FakeCRUDDivisionVote)
    monkeypatch.setattr(report_service, "CRUDMinutesDivision", _FakeCRUDMinutesDivision)
    monkeypatch.setattr(report_service, "CRUDMinutes", _FakeCRUDMinutes)
    monkeypatch.setattr(report_service, "CRUDAttendance", _FakeCRUDAttendance)

    def get_membership_id_to_person(
        membership_ids: list[int], session: Session
    ) -> dict[int, Person]:
        assert membership_ids == [_LINKED_MEMBERSHIP_ID]
        return {_LINKED_MEMBERSHIP_ID: Person(id=7, canonical_name="Tan Ah  Kow")}

    monkeypatch.setattr(
        report_service, "get_membership_id_to_person", get_membership_id_to_person
    )


def _get_divisions() -> dict[int, Any]:
    divisions = report_service._get_report_division_data(
        _REPORT_ID,
        _SITTING_DATE,
        None,  # type: ignore[arg-type]
    )
    return {division.count_line_ordinal: division for division in divisions}


def test_a_hansard_list_keeps_linked_and_unlinked_names_and_absent_rows() -> None:
    division = _get_divisions()[_COUNT_LINE_ORDINAL]

    assert division.list_source == DivisionVoteListSource.HANSARD
    assert division.minutes_sitting_date is None
    assert division.minutes_file_url is None
    linked, unlinked, absent = division.votes
    assert (linked.person_id, linked.person_slug, linked.person_name) == (
        7,
        "tan-ah-kow",
        "Tan Ah  Kow",
    )
    assert linked.party == "PAP"
    assert (unlinked.person_id, unlinked.person_slug, unlinked.person_name) == (
        None,
        None,
        None,
    )
    assert unlinked.printed_name == "printed 2"
    assert absent.vote_choice == DivisionVoteChoice.ABSENT


def test_a_minutes_list_carries_the_minutes_sitting_date_and_file_url() -> None:
    division = _get_divisions()[_COUNT_LINE_ORDINAL + 10]

    assert division.list_source == DivisionVoteListSource.MINUTES
    assert division.minutes_sitting_date == _MINUTES_SITTING_DATE
    assert division.minutes_file_url == _MINUTES_FILE_URL
    assert len(division.votes) == 1


def test_a_division_with_both_lists_answers_the_hansard_list() -> None:
    division = _get_divisions()[_COUNT_LINE_ORDINAL + 20]

    assert division.list_source == DivisionVoteListSource.HANSARD
    assert division.minutes_file_url is None
    assert [vote.vote_choice for vote in division.votes] == [DivisionVoteChoice.NO]


def test_a_division_with_no_vote_rows_gets_no_entry() -> None:
    assert _COUNT_LINE_ORDINAL + 30 not in _get_divisions()


def test_a_division_with_no_speech_ordinal_gets_no_entry() -> None:
    assert len(_get_divisions()) == 3


def test_a_linked_vote_carries_the_seat_its_sitting_prints() -> None:
    linked, unlinked, _absent = _get_divisions()[_COUNT_LINE_ORDINAL].votes

    assert linked.constituency == _LINKED_SEAT
    assert unlinked.constituency == ""


def test_a_linked_member_missing_from_the_sitting_list_gets_no_seat(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        report_service, "CRUDAttendance", _FakeCRUDAttendanceWithoutLinkedMember
    )

    linked = _get_divisions()[_COUNT_LINE_ORDINAL].votes[0]

    assert linked.person_id == 7
    assert linked.constituency == ""
