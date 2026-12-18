from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional

import pytest
from sqlmodel import Session

from database.attendance import Attendance
from database.legislative_assembly import LegislativeAssembly
from database.party_affiliation import PartyAffiliation
from database.person import Person
from database.speaker import Speaker
from enums import DatePrecision
from exceptions.legislative_assembly import (
    LegislativeAssemblySittingOutsideTermsException,
)
from schemas.person import GetPersonResponse, MembershipData
from services import person as person_service

_PERSON_ID = 255
_PARLIAMENT_ZERO = 0
_PARLIAMENT_ONE = 1
_ELECTION_YEAR_1955 = 1955
_ELECTION_YEAR_1959 = 1959
_ELECTION_YEAR_1963 = 1963
_MEMBER_ROW_ID = 1
_HEAD_OF_STATE_ROW_ID = 2
_FIRST_PARLIAMENT_ROW_ID = 3
_SPEAKER_ROW_PARTY = "Speaker row party"
_LABOUR_FRONT = "Labour Front"
_PEOPLES_ACTION_PARTY = "People's Action Party"
_INDEPENDENT = "Independent"
_TANGLIN = "Tanglin"
_BUKIT_TIMAH = "Bukit Timah"
_NEE_SOON = "Nee Soon"
_ASSEMBLY_ONLY_SEAT = "Assembly only seat"
_SITTING_1955_FIRST = date(1955, 5, 10)
_SITTING_1955_SECOND = date(1955, 6, 1)
_SITTING_1959_FIRST = date(1959, 7, 1)
_SITTING_1959_SECOND = date(1959, 8, 5)
_SITTING_1960 = date(1960, 3, 10)
_SITTING_1960_ADDRESS = date(1960, 7, 20)
_SITTING_1963_ADDRESS = date(1963, 11, 29)
_SITTING_1964 = date(1964, 2, 10)
_SITTING_BETWEEN_TERMS = date(1959, 5, 1)
_SPAN_1955_POLLING_DAY = date(1955, 4, 2)
_SPAN_1957 = date(1957, 9, 12)
_SPAN_1961 = date(1961, 11, 20)
_SPAN_1961_INDEPENDENT = date(1961, 9, 14)
_SPAN_1966 = date(1966, 1, 1)
_SPAN_BEFORE_1959_TERM = date(1954, 11, 21)
_LEGISLATIVE_ASSEMBLIES = (
    LegislativeAssembly(
        election_year=_ELECTION_YEAR_1955,
        polling_day=date(1955, 4, 2),
        first_sitting_date=date(1955, 4, 22),
        last_sitting_date=date(1959, 3, 19),
    ),
    LegislativeAssembly(
        election_year=_ELECTION_YEAR_1959,
        polling_day=date(1959, 5, 30),
        first_sitting_date=date(1959, 7, 1),
        last_sitting_date=date(1963, 8, 1),
    ),
    LegislativeAssembly(
        election_year=_ELECTION_YEAR_1963,
        polling_day=date(1963, 9, 21),
        first_sitting_date=date(1963, 10, 22),
        last_sitting_date=date(1965, 6, 16),
    ),
)


def _get_membership(
    membership_id: int, parliament_number: int, is_member: bool
) -> Speaker:
    return Speaker(
        id=membership_id,
        name="Gan Kim Yong",
        party=_SPEAKER_ROW_PARTY,
        parliament_number=parliament_number,
        is_legislative_assembly=False,
        is_member=is_member,
        person_id=_PERSON_ID,
    )


def _get_attendance(
    attendance_id: int,
    speaker_id: int,
    sitting_id: int,
    location_name: Optional[str],
) -> Attendance:
    return Attendance(
        id=attendance_id,
        speaker_id=speaker_id,
        sitting_id=sitting_id,
        location_name=location_name,
        is_present=True,
    )


def _get_party_affiliation(
    party_affiliation_id: int, speaker_id: int, party: str, started_on: date
) -> PartyAffiliation:
    return PartyAffiliation(
        id=party_affiliation_id,
        speaker_id=speaker_id,
        party=party,
        started_on=started_on,
        started_on_precision=DatePrecision.DAY,
        event="",
        is_started_on_upper_bound=False,
    )


@dataclass(frozen=True)
class _Scenario:
    memberships: list[Speaker]
    attendances: list[Attendance] = field(default_factory=list)
    sitting_id_to_sitting_date: dict[int, date] = field(default_factory=dict)
    membership_id_to_speech_sitting_dates: dict[int, list[date]] = field(
        default_factory=dict
    )
    party_affiliations: list[PartyAffiliation] = field(default_factory=list)
    membership_id_to_location_names: dict[int, list[str]] = field(default_factory=dict)
    report_id_to_speech_count: dict[int, int] = field(default_factory=dict)
    report_id_to_parliament_number: dict[int, int] = field(default_factory=dict)
    report_id_to_sitting_date: dict[int, datetime] = field(default_factory=dict)
    asked_report_ids: list[int] = field(default_factory=list)
    parliament_number_to_present_count: dict[int, int] = field(default_factory=dict)


def _stub_reads(monkeypatch: pytest.MonkeyPatch, scenario: _Scenario) -> None:
    class FakePerson:
        def __init__(self, session: Session):
            pass

        def get_by_ids(self, person_ids: list[int]) -> list[Person]:
            return [Person(id=_PERSON_ID, canonical_name="Gan Kim Yong")]

        def get(self, person_id: int) -> Optional[Person]:
            return Person(id=person_id, canonical_name="Gan Kim Yong")

    class FakeMembership:
        def __init__(self, session: Session):
            pass

        def get_all_filtered(
            self,
            parliament_number: Optional[int],
            is_legislative_assembly: Optional[bool],
            party: Optional[str],
            location_name: Optional[str],
        ) -> list[Speaker]:
            return scenario.memberships

        def get_all_by_person_ids(self, person_ids: list[int]) -> list[Speaker]:
            return scenario.memberships

        def get_all_by_person_id(self, person_id: int) -> list[Speaker]:
            return scenario.memberships

    class FakeAttendance:
        def __init__(self, session: Session):
            pass

        def get_all_by_membership_ids_and_sitting_date_before(
            self, membership_ids: list[int], sitting_date: date
        ) -> list[Attendance]:
            return scenario.attendances

        def get_sitting_id_to_sitting_date_by_membership_ids_and_sitting_date_before(
            self, membership_ids: list[int], sitting_date: date
        ) -> dict[int, date]:
            return scenario.sitting_id_to_sitting_date

        def get_membership_id_to_location_names_by_membership_ids_in_own_parliament(
            self, membership_ids: list[int]
        ) -> dict[int, list[str]]:
            return scenario.membership_id_to_location_names

        def get_all_membership_ids_at_max_sitting_date(self) -> list[int]:
            return []

        def get_parliament_number_to_count_by_membership_ids_and_is_present(
            self, membership_ids: list[int], is_present: bool
        ) -> dict[int, int]:
            if is_present:
                return scenario.parliament_number_to_present_count
            return {}

        def get_membership_id_to_first_sitting_date_by_membership_ids_in_own_parliament(
            self, membership_ids: list[int]
        ) -> dict[int, date]:
            return {}

        def get_membership_id_to_last_sitting_date_by_membership_ids_in_own_parliament(
            self, membership_ids: list[int]
        ) -> dict[int, date]:
            return {}

        def get_membership_id_to_count_by_membership_ids_and_is_present_in_own_parliament(
            self, membership_ids: list[int], is_present: bool
        ) -> dict[int, int]:
            return {}

    class FakeSpeech:
        def __init__(self, session: Session):
            pass

        def get_membership_id_to_sitting_dates_by_membership_ids_and_sitting_date_before(
            self, membership_ids: list[int], sitting_date: date
        ) -> dict[int, list[date]]:
            return scenario.membership_id_to_speech_sitting_dates

        def get_report_id_to_speech_count_by_membership_ids(
            self, membership_ids: list[int]
        ) -> dict[int, int]:
            return scenario.report_id_to_speech_count

    class FakePartyAffiliation:
        def __init__(self, session: Session):
            pass

        def get_all_by_membership_ids(
            self, membership_ids: list[int]
        ) -> list[PartyAffiliation]:
            return scenario.party_affiliations

    class FakeLegislativeAssembly:
        def __init__(self, session: Session):
            pass

        def get_all(self) -> list[LegislativeAssembly]:
            return list(_LEGISLATIVE_ASSEMBLIES)

    class FakePersonNameSpelling:
        def __init__(self, session: Session):
            pass

        def get_all_by_person_ids(self, person_ids: list[int]) -> list[object]:
            return []

    class FakeReport:
        def __init__(self, session: Session):
            pass

        def get_by_ids(self, report_ids: list[int]) -> list[object]:
            return []

        def get_id_to_parliament_number_by_ids(
            self, report_ids: list[int]
        ) -> dict[int, int]:
            return {
                report_id: parliament_number
                for report_id, parliament_number in (
                    scenario.report_id_to_parliament_number.items()
                )
                if report_id in report_ids
            }

        def get_id_to_sitting_date_by_ids(
            self, report_ids: list[int]
        ) -> dict[int, datetime]:
            return {
                report_id: sitting_date
                for report_id, sitting_date in scenario.report_id_to_sitting_date.items()
                if report_id in report_ids
            }

    class FakeReportAsker:
        def __init__(self, session: Session):
            pass

        def get_all_report_ids_by_membership_ids(
            self, membership_ids: list[int]
        ) -> list[int]:
            return scenario.asked_report_ids

    monkeypatch.setattr(person_service, "_cached_all_persons", None)
    monkeypatch.setattr(person_service, "CRUDPerson", FakePerson)
    monkeypatch.setattr(person_service, "CRUDMembership", FakeMembership)
    monkeypatch.setattr(person_service, "CRUDAttendance", FakeAttendance)
    monkeypatch.setattr(person_service, "CRUDSpeech", FakeSpeech)
    monkeypatch.setattr(person_service, "CRUDPartyAffiliation", FakePartyAffiliation)
    monkeypatch.setattr(
        person_service, "CRUDLegislativeAssembly", FakeLegislativeAssembly
    )
    monkeypatch.setattr(
        person_service, "CRUDPersonNameSpelling", FakePersonNameSpelling
    )
    monkeypatch.setattr(person_service, "CRUDReport", FakeReport)
    monkeypatch.setattr(person_service, "CRUDReportAsker", FakeReportAsker)


def _get_membership_datas(
    monkeypatch: pytest.MonkeyPatch, scenario: _Scenario
) -> list[MembershipData]:
    _stub_reads(monkeypatch, scenario)
    persons = person_service.get_all_persons(None, None, None, Session()).persons
    return persons[0].memberships


def _get_person_response(
    monkeypatch: pytest.MonkeyPatch, scenario: _Scenario
) -> GetPersonResponse:
    _stub_reads(monkeypatch, scenario)
    return person_service.get_person(_PERSON_ID, Session())


def test_a_member_row_with_attendance_in_two_terms_gives_two_memberships_with_spans_by_period(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_MEMBER_ROW_ID, _PARLIAMENT_ZERO, True)],
        attendances=[
            _get_attendance(1, _MEMBER_ROW_ID, 1, _TANGLIN),
            _get_attendance(2, _MEMBER_ROW_ID, 2, _TANGLIN),
        ],
        sitting_id_to_sitting_date={1: _SITTING_1955_FIRST, 2: _SITTING_1959_SECOND},
        party_affiliations=[
            _get_party_affiliation(
                1, _MEMBER_ROW_ID, _LABOUR_FRONT, _SPAN_1955_POLLING_DAY
            ),
            _get_party_affiliation(
                2, _MEMBER_ROW_ID, _PEOPLES_ACTION_PARTY, _SPAN_1957
            ),
        ],
    )

    membership_datas = _get_membership_datas(monkeypatch, scenario)

    assert [
        (
            membership_data.legislative_assembly_election_year,
            membership_data.party,
            [
                party_affiliation.started_on
                for party_affiliation in membership_data.party_affiliations
            ],
        )
        for membership_data in membership_datas
    ] == [
        (
            _ELECTION_YEAR_1955,
            _LABOUR_FRONT,
            [_SPAN_1955_POLLING_DAY, _SPAN_1957],
        ),
        (_ELECTION_YEAR_1959, _PEOPLES_ACTION_PARTY, []),
    ]


def test_a_span_tie_on_the_start_date_takes_the_higher_id(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_MEMBER_ROW_ID, _PARLIAMENT_ZERO, True)],
        attendances=[_get_attendance(1, _MEMBER_ROW_ID, 1, _TANGLIN)],
        sitting_id_to_sitting_date={1: _SITTING_1955_FIRST},
        party_affiliations=[
            _get_party_affiliation(
                9, _MEMBER_ROW_ID, _PEOPLES_ACTION_PARTY, _SPAN_1955_POLLING_DAY
            ),
            _get_party_affiliation(
                5, _MEMBER_ROW_ID, _LABOUR_FRONT, _SPAN_1955_POLLING_DAY
            ),
        ],
    )

    membership_datas = _get_membership_datas(monkeypatch, scenario)

    assert [membership_data.party for membership_data in membership_datas] == [
        _PEOPLES_ACTION_PARTY
    ]


def test_a_span_dated_after_the_first_list_date_is_ignored(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_MEMBER_ROW_ID, _PARLIAMENT_ZERO, True)],
        attendances=[_get_attendance(1, _MEMBER_ROW_ID, 1, _TANGLIN)],
        sitting_id_to_sitting_date={1: _SITTING_1955_FIRST},
        party_affiliations=[
            _get_party_affiliation(1, _MEMBER_ROW_ID, _LABOUR_FRONT, _SPAN_1957)
        ],
    )

    membership_datas = _get_membership_datas(monkeypatch, scenario)

    assert [membership_data.party for membership_data in membership_datas] == [
        _SPEAKER_ROW_PARTY
    ]


def test_a_term_with_only_null_locations_has_no_seat_and_keeps_the_span_rule(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_MEMBER_ROW_ID, _PARLIAMENT_ZERO, True)],
        attendances=[_get_attendance(1, _MEMBER_ROW_ID, 1, None)],
        sitting_id_to_sitting_date={1: _SITTING_1955_FIRST},
        party_affiliations=[
            _get_party_affiliation(
                1, _MEMBER_ROW_ID, _LABOUR_FRONT, _SPAN_1955_POLLING_DAY
            )
        ],
    )

    membership_datas = _get_membership_datas(monkeypatch, scenario)

    assert [
        (membership_data.constituencies, membership_data.party)
        for membership_data in membership_datas
    ] == [([], _LABOUR_FRONT)]


def test_the_seats_of_a_term_come_in_the_order_they_first_appear(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_MEMBER_ROW_ID, _PARLIAMENT_ZERO, True)],
        attendances=[
            _get_attendance(1, _MEMBER_ROW_ID, 1, _TANGLIN),
            _get_attendance(2, _MEMBER_ROW_ID, 2, _BUKIT_TIMAH),
            _get_attendance(3, _MEMBER_ROW_ID, 3, _TANGLIN),
        ],
        sitting_id_to_sitting_date={
            1: _SITTING_1955_FIRST,
            2: _SITTING_1955_SECOND,
            3: _SITTING_1955_SECOND,
        },
    )

    membership_datas = _get_membership_datas(monkeypatch, scenario)

    assert [membership_data.constituencies for membership_data in membership_datas] == [
        [_TANGLIN, _BUKIT_TIMAH]
    ]


def test_a_member_and_a_head_of_state_row_in_one_term_give_two_memberships_member_first(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[
            _get_membership(_HEAD_OF_STATE_ROW_ID, _PARLIAMENT_ZERO, False),
            _get_membership(_MEMBER_ROW_ID, _PARLIAMENT_ZERO, True),
        ],
        attendances=[_get_attendance(1, _MEMBER_ROW_ID, 1, _TANGLIN)],
        sitting_id_to_sitting_date={1: _SITTING_1955_FIRST},
        membership_id_to_speech_sitting_dates={
            _HEAD_OF_STATE_ROW_ID: [_SITTING_1955_FIRST, _SITTING_1955_SECOND]
        },
    )

    membership_datas = _get_membership_datas(monkeypatch, scenario)

    assert [
        (
            membership_data.legislative_assembly_election_year,
            membership_data.is_member,
            membership_data.constituencies,
        )
        for membership_data in membership_datas
    ] == [
        (_ELECTION_YEAR_1955, True, [_TANGLIN]),
        (_ELECTION_YEAR_1955, False, []),
    ]


def test_a_first_parliament_row_with_term_attendance_gives_its_own_row_and_a_term_row(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_FIRST_PARLIAMENT_ROW_ID, _PARLIAMENT_ONE, True)],
        attendances=[
            _get_attendance(1, _FIRST_PARLIAMENT_ROW_ID, 1, _ASSEMBLY_ONLY_SEAT)
        ],
        sitting_id_to_sitting_date={1: _SITTING_1964},
        membership_id_to_location_names={_FIRST_PARLIAMENT_ROW_ID: [_NEE_SOON]},
    )

    membership_datas = _get_membership_datas(monkeypatch, scenario)

    assert [
        (
            membership_data.parliament_number,
            membership_data.legislative_assembly_election_year,
            membership_data.constituencies,
        )
        for membership_data in membership_datas
    ] == [
        (_PARLIAMENT_ZERO, _ELECTION_YEAR_1963, [_ASSEMBLY_ONLY_SEAT]),
        (_PARLIAMENT_ONE, None, [_NEE_SOON]),
    ]


def test_an_attendance_dated_between_terms_on_a_assembly_row_raises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_MEMBER_ROW_ID, _PARLIAMENT_ZERO, True)],
        attendances=[_get_attendance(1, _MEMBER_ROW_ID, 1, _TANGLIN)],
        sitting_id_to_sitting_date={1: _SITTING_BETWEEN_TERMS},
    )

    with pytest.raises(LegislativeAssemblySittingOutsideTermsException):
        _get_membership_datas(monkeypatch, scenario)


def test_an_assembly_row_with_no_attendance_and_no_speech_gives_one_fallback_row(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_MEMBER_ROW_ID, _PARLIAMENT_ZERO, True)],
        party_affiliations=[
            _get_party_affiliation(
                1, _MEMBER_ROW_ID, _LABOUR_FRONT, _SPAN_1955_POLLING_DAY
            )
        ],
    )

    membership_datas = _get_membership_datas(monkeypatch, scenario)

    assert [
        (
            membership_data.legislative_assembly_election_year,
            membership_data.party,
            len(membership_data.party_affiliations),
        )
        for membership_data in membership_datas
    ] == [(None, _SPEAKER_ROW_PARTY, 1)]


def test_an_unflagged_head_of_state_row_in_the_first_parliament_gets_a_row_for_each_term_it_addressed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_HEAD_OF_STATE_ROW_ID, _PARLIAMENT_ONE, False)],
        membership_id_to_speech_sitting_dates={
            _HEAD_OF_STATE_ROW_ID: [_SITTING_1960_ADDRESS, _SITTING_1963_ADDRESS]
        },
    )

    membership_datas = _get_membership_datas(monkeypatch, scenario)
    assembly_term_memberships = (
        person_service._get_membership_id_to_assembly_term_memberships(
            scenario.memberships, [], list(_LEGISLATIVE_ASSEMBLIES), Session()
        )
    )

    assert [
        (
            membership_data.parliament_number,
            membership_data.legislative_assembly_election_year,
            membership_data.is_member,
        )
        for membership_data in membership_datas
    ] == [
        (_PARLIAMENT_ZERO, _ELECTION_YEAR_1959, False),
        (_PARLIAMENT_ZERO, _ELECTION_YEAR_1963, False),
        (_PARLIAMENT_ONE, None, False),
    ]
    assert [
        assembly_term_membership.address_count
        for assembly_term_membership in assembly_term_memberships[_HEAD_OF_STATE_ROW_ID]
    ] == [1, 1]


def test_a_span_lands_on_the_term_or_the_first_parliament_row_that_holds_its_start(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_FIRST_PARLIAMENT_ROW_ID, _PARLIAMENT_ONE, True)],
        attendances=[_get_attendance(1, _FIRST_PARLIAMENT_ROW_ID, 1, _TANGLIN)],
        sitting_id_to_sitting_date={1: _SITTING_1960},
        party_affiliations=[
            _get_party_affiliation(
                1, _FIRST_PARLIAMENT_ROW_ID, _PEOPLES_ACTION_PARTY, _SPAN_1961
            ),
            _get_party_affiliation(
                2, _FIRST_PARLIAMENT_ROW_ID, _INDEPENDENT, _SPAN_1966
            ),
        ],
    )

    membership_datas = _get_membership_datas(monkeypatch, scenario)

    assert [
        (
            membership_data.legislative_assembly_election_year,
            [
                party_affiliation.party
                for party_affiliation in membership_data.party_affiliations
            ],
        )
        for membership_data in membership_datas
    ] == [(_ELECTION_YEAR_1959, [_PEOPLES_ACTION_PARTY]), (None, [_INDEPENDENT])]


def test_a_term_reads_the_party_on_its_first_list_date_not_a_later_span(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_MEMBER_ROW_ID, _PARLIAMENT_ZERO, True)],
        attendances=[
            _get_attendance(1, _MEMBER_ROW_ID, 1, _TANGLIN),
            _get_attendance(2, _MEMBER_ROW_ID, 2, _TANGLIN),
        ],
        sitting_id_to_sitting_date={1: _SITTING_1959_FIRST, 2: _SITTING_1959_SECOND},
        party_affiliations=[
            _get_party_affiliation(
                1, _MEMBER_ROW_ID, _PEOPLES_ACTION_PARTY, _SPAN_BEFORE_1959_TERM
            ),
            _get_party_affiliation(
                2, _MEMBER_ROW_ID, _INDEPENDENT, _SPAN_1961_INDEPENDENT
            ),
        ],
    )

    membership_datas = _get_membership_datas(monkeypatch, scenario)

    assert [membership_data.party for membership_data in membership_datas] == [
        _PEOPLES_ACTION_PARTY
    ]


def test_a_first_parliament_row_shows_only_the_seats_of_its_own_parliament(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_FIRST_PARLIAMENT_ROW_ID, _PARLIAMENT_ONE, True)],
        attendances=[
            _get_attendance(1, _FIRST_PARLIAMENT_ROW_ID, 1, _ASSEMBLY_ONLY_SEAT)
        ],
        sitting_id_to_sitting_date={1: _SITTING_1964},
        membership_id_to_location_names={_FIRST_PARLIAMENT_ROW_ID: [_NEE_SOON]},
    )

    membership_datas = _get_membership_datas(monkeypatch, scenario)

    assert [
        membership_data.constituencies
        for membership_data in membership_datas
        if membership_data.parliament_number == _PARLIAMENT_ONE
    ] == [[_NEE_SOON]]


def test_a_head_of_state_row_counts_its_distinct_sitting_dates_as_addresses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_HEAD_OF_STATE_ROW_ID, _PARLIAMENT_ZERO, False)],
        membership_id_to_speech_sitting_dates={
            _HEAD_OF_STATE_ROW_ID: [
                _SITTING_1955_FIRST,
                _SITTING_1955_FIRST,
                _SITTING_1955_SECOND,
            ]
        },
    )

    person = _get_person_response(monkeypatch, scenario)

    assert [
        (
            membership.legislative_assembly_election_year,
            membership.address_count,
            membership.present_count,
            membership.absent_count,
        )
        for membership in person.memberships
    ] == [(_ELECTION_YEAR_1955, 2, 0, 0)]


def test_the_parliament_counts_of_a_member_split_by_term(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_MEMBER_ROW_ID, _PARLIAMENT_ZERO, True)],
        attendances=[
            _get_attendance(1, _MEMBER_ROW_ID, 1, _TANGLIN),
            _get_attendance(2, _MEMBER_ROW_ID, 2, _TANGLIN),
            _get_attendance(3, _MEMBER_ROW_ID, 3, _TANGLIN),
        ],
        sitting_id_to_sitting_date={
            1: _SITTING_1955_FIRST,
            2: _SITTING_1959_FIRST,
            3: _SITTING_1959_SECOND,
        },
        report_id_to_speech_count={10: 3, 11: 5},
        report_id_to_parliament_number={10: _PARLIAMENT_ZERO, 11: _PARLIAMENT_ZERO},
        report_id_to_sitting_date={
            10: datetime(1955, 5, 10),
            11: datetime(1959, 8, 5),
        },
        asked_report_ids=[10],
        parliament_number_to_present_count={_PARLIAMENT_ZERO: 99},
    )

    person = _get_person_response(monkeypatch, scenario)

    assert [
        (
            parliament_count.parliament_number,
            parliament_count.legislative_assembly_election_year,
            parliament_count.speech_count,
            parliament_count.questions_asked_count,
            parliament_count.present_count,
            parliament_count.absent_count,
        )
        for parliament_count in person.parliament_counts
    ] == [
        (_PARLIAMENT_ZERO, _ELECTION_YEAR_1955, 3, 1, 1, 0),
        (_PARLIAMENT_ZERO, _ELECTION_YEAR_1959, 5, 0, 2, 0),
    ]


def test_an_assembly_report_dated_outside_every_term_raises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scenario = _Scenario(
        memberships=[_get_membership(_MEMBER_ROW_ID, _PARLIAMENT_ZERO, True)],
        report_id_to_speech_count={10: 3},
        report_id_to_parliament_number={10: _PARLIAMENT_ZERO},
        report_id_to_sitting_date={10: datetime(1959, 5, 1)},
    )

    with pytest.raises(LegislativeAssemblySittingOutsideTermsException):
        _get_person_response(monkeypatch, scenario)
