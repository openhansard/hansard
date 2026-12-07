from datetime import date, datetime, timezone
from typing import Any

import pytest
from sqlmodel import Session

from database.attendance_office import AttendanceOffice
from database.legislative_assembly import LegislativeAssembly
from database.speaker import Speaker
from enums import AttendanceOfficeSource, OfficeClass
from exceptions.legislative_assembly import (
    LegislativeAssemblySittingOutsideTermsException,
)
from schemas.office import OfficeLaneData, PrintedRangeData, PrintEvidenceData
from services import office as office_service

_PRIME_MINISTER = "Prime Minister"
_MINISTER_FOR_LAW = "Minister for Law"
_MINISTER_FOR_LAW_AND_NATIONAL_DEVELOPMENT = "Minister for Law and National Development"
_ELECTION_YEAR_1955 = 1955
_ELECTION_YEAR_1959 = 1959
_ELECTION_YEAR_1963 = 1963
_TERM_1955_POLLING_DAY = date(1955, 4, 2)
_TERM_1955_FIRST_SITTING_DATE = date(1955, 4, 22)
_TERM_1955_LAST_SITTING_DATE = date(1959, 3, 19)
_TERM_1959_POLLING_DAY = date(1959, 5, 30)
_TERM_1959_FIRST_SITTING_DATE = date(1959, 7, 1)
_TERM_1959_LAST_SITTING_DATE = date(1963, 8, 1)
_TERM_1963_POLLING_DAY = date(1963, 9, 21)
_TERM_1963_FIRST_SITTING_DATE = date(1963, 10, 22)
_TERM_1963_LAST_SITTING_DATE = date(1965, 6, 16)
_LEGISLATIVE_ASSEMBLIES = (
    LegislativeAssembly(
        election_year=_ELECTION_YEAR_1955,
        polling_day=_TERM_1955_POLLING_DAY,
        first_sitting_date=_TERM_1955_FIRST_SITTING_DATE,
        last_sitting_date=_TERM_1955_LAST_SITTING_DATE,
    ),
    LegislativeAssembly(
        election_year=_ELECTION_YEAR_1959,
        polling_day=_TERM_1959_POLLING_DAY,
        first_sitting_date=_TERM_1959_FIRST_SITTING_DATE,
        last_sitting_date=_TERM_1959_LAST_SITTING_DATE,
    ),
    LegislativeAssembly(
        election_year=_ELECTION_YEAR_1963,
        polling_day=_TERM_1963_POLLING_DAY,
        first_sitting_date=_TERM_1963_FIRST_SITTING_DATE,
        last_sitting_date=_TERM_1963_LAST_SITTING_DATE,
    ),
)


def _get_evidence(sitting_date: date) -> PrintEvidenceData:
    return PrintEvidenceData(
        sitting_date=sitting_date,
        entry_line_printed=f"printed on {sitting_date.isoformat()}",
        source=AttendanceOfficeSource.AFTER_CONSTITUENCY_BRACKET,
        extracted_at=datetime(2026, 11, 1, tzinfo=timezone.utc),
    )


def _get_range(
    office_printed: str, first_sitting_date: date, last_sitting_date: date, count: int
) -> PrintedRangeData:
    return PrintedRangeData(
        office_printed=office_printed,
        office_class=OfficeClass.MINISTER,
        ministries=[],
        lanes=[OfficeLaneData(name=office_printed, role="", slug=None)],
        sitting_count=count,
        first_print=_get_evidence(first_sitting_date),
        last_print=_get_evidence(last_sitting_date),
        misread=None,
        minutes_titles=[],
    )


def _get_membership(membership_id: int, parliament_number: int) -> Speaker:
    return Speaker(
        id=membership_id,
        name="A",
        party="",
        parliament_number=parliament_number,
        is_legislative_assembly=parliament_number == 0,
        is_member=True,
        person_id=1,
    )


def _get_attendance_office(sitting_date: date) -> AttendanceOffice:
    evidence = _get_evidence(sitting_date)
    return AttendanceOffice(
        id=sitting_date.toordinal(),
        office_printed="",
        entry_line_printed=evidence.entry_line_printed,
        source=evidence.source,
        extracted_at=evidence.extracted_at,
        attendance_id=sitting_date.toordinal(),
    )


def _patch_sittings(
    monkeypatch: pytest.MonkeyPatch, sitting_dates: list[date]
) -> list[tuple[Any, ...]]:
    calls: list[tuple[Any, ...]] = []

    class FakeCRUDAttendanceOffice:
        def __init__(self, session: Session):
            self.session = session

        def get_sitting_date_to_attendance_office_by_membership_id_and_office_printed_and_sitting_date_from_and_sitting_date_to(
            self,
            membership_id: int,
            office_printed: str,
            sitting_date_from: date,
            sitting_date_to: date,
        ) -> dict[date, AttendanceOffice]:
            calls.append((membership_id, office_printed))
            return {
                sitting_date: _get_attendance_office(sitting_date)
                for sitting_date in sitting_dates
                if sitting_date_from <= sitting_date <= sitting_date_to
            }

    monkeypatch.setattr(
        office_service, "CRUDAttendanceOffice", FakeCRUDAttendanceOffice
    )
    return calls


def test_a_range_across_8_december_1965_is_split_into_the_two_headings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sitting_dates = [
        date(1965, 6, 15),
        date(1965, 6, 16),
        date(1965, 12, 8),
        date(1965, 12, 9),
        date(1966, 1, 5),
    ]
    _patch_sittings(monkeypatch, sitting_dates)
    prime_minister = _get_range(_PRIME_MINISTER, date(1965, 6, 15), date(1966, 1, 5), 5)

    membership_datas = office_service._get_person_printed_ranges_membership_datas(
        _get_membership(30, 1),
        [prime_minister],
        list(_LEGISLATIVE_ASSEMBLIES),
        None,  # type: ignore[arg-type]
    )

    first_parliament, assembly = membership_datas
    assert (first_parliament.parliament_number, first_parliament.membership_id) == (
        1,
        30,
    )
    assert first_parliament.is_continued_into_parliament_1 is False
    assert [
        (
            printed_range.first_print.sitting_date,
            printed_range.last_print.sitting_date,
            printed_range.sitting_count,
        )
        for printed_range in first_parliament.ranges
    ] == [(date(1965, 12, 8), date(1966, 1, 5), 3)]
    assert (assembly.parliament_number, assembly.membership_id) == (0, 30)
    assert assembly.legislative_assembly_election_year == _ELECTION_YEAR_1963
    assert first_parliament.legislative_assembly_election_year is None
    assert assembly.is_continued_into_parliament_1 is True
    assert [
        (
            printed_range.first_print.sitting_date,
            printed_range.last_print.sitting_date,
            printed_range.sitting_count,
        )
        for printed_range in assembly.ranges
    ] == [(date(1965, 6, 15), date(1965, 6, 16), 2)]
    assert assembly.ranges[0].first_print == prime_minister.first_print
    assert first_parliament.ranges[0].last_print == prime_minister.last_print


def test_a_range_that_ends_before_8_december_1965_sits_wholly_under_the_assembly(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_sittings(monkeypatch, [date(1964, 11, 2), date(1965, 6, 16)])
    minister_for_law = _get_range(
        _MINISTER_FOR_LAW, date(1964, 11, 2), date(1965, 6, 16), 2
    )

    first_parliament, assembly = (
        office_service._get_person_printed_ranges_membership_datas(
            _get_membership(5, 1),
            [minister_for_law],
            list(_LEGISLATIVE_ASSEMBLIES),
            None,  # type: ignore[arg-type]
        )
    )

    assert first_parliament.ranges == []
    assert assembly.ranges == [minister_for_law]
    assert assembly.legislative_assembly_election_year == _ELECTION_YEAR_1963
    assert assembly.is_continued_into_parliament_1 is True


def test_a_range_from_8_december_1965_stays_under_parliament_1_without_a_query(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = _patch_sittings(monkeypatch, [])
    barker_office = _get_range(
        _MINISTER_FOR_LAW_AND_NATIONAL_DEVELOPMENT,
        date(1965, 12, 8),
        date(1968, 1, 24),
        52,
    )

    membership_datas = office_service._get_person_printed_ranges_membership_datas(
        _get_membership(5, 1),
        [barker_office],
        list(_LEGISLATIVE_ASSEMBLIES),
        None,  # type: ignore[arg-type]
    )

    assert len(membership_datas) == 1
    assert membership_datas[0].ranges == [barker_office]
    assert membership_datas[0].is_continued_into_parliament_1 is False
    assert calls == []


def test_a_membership_of_another_parliament_is_returned_as_stored(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = _patch_sittings(monkeypatch, [])
    office = _get_range(_PRIME_MINISTER, date(1968, 2, 1), date(1968, 3, 1), 4)

    membership_datas = office_service._get_person_printed_ranges_membership_datas(
        _get_membership(68, 2),
        [office],
        list(_LEGISLATIVE_ASSEMBLIES),
        None,  # type: ignore[arg-type]
    )

    assert [
        (membership_data.parliament_number, membership_data.ranges)
        for membership_data in membership_datas
    ] == [(2, [office])]
    assert calls == []


def test_without_terms_a_range_across_8_december_1965_keeps_the_ministry_split(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sitting_dates = [
        date(1965, 6, 15),
        date(1965, 6, 16),
        date(1965, 12, 8),
        date(1965, 12, 9),
        date(1966, 1, 5),
    ]
    _patch_sittings(monkeypatch, sitting_dates)
    prime_minister = _get_range(_PRIME_MINISTER, date(1965, 6, 15), date(1966, 1, 5), 5)

    first_parliament, assembly = (
        office_service._get_person_printed_ranges_membership_datas(
            _get_membership(30, 1),
            [prime_minister],
            [],
            None,  # type: ignore[arg-type]
        )
    )

    assert (
        first_parliament.parliament_number,
        first_parliament.legislative_assembly_election_year,
        first_parliament.is_continued_into_parliament_1,
        [printed_range.sitting_count for printed_range in first_parliament.ranges],
    ) == (1, None, False, [3])
    assert (
        assembly.parliament_number,
        assembly.legislative_assembly_election_year,
        assembly.is_continued_into_parliament_1,
        [printed_range.sitting_count for printed_range in assembly.ranges],
    ) == (0, None, True, [2])


def test_an_assembly_range_across_two_terms_is_split_into_an_entry_for_each_term(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_sittings(
        monkeypatch,
        [
            date(1958, 6, 10),
            _TERM_1955_LAST_SITTING_DATE,
            _TERM_1959_FIRST_SITTING_DATE,
            date(1960, 2, 2),
        ],
    )
    minister = _get_range(_PRIME_MINISTER, date(1958, 6, 10), date(1960, 2, 2), 4)

    membership_datas = office_service._get_person_printed_ranges_membership_datas(
        _get_membership(7, 0),
        [minister],
        list(_LEGISLATIVE_ASSEMBLIES),
        None,  # type: ignore[arg-type]
    )

    assert [
        (
            membership_data.parliament_number,
            membership_data.legislative_assembly_election_year,
            membership_data.is_continued_into_parliament_1,
            [
                (
                    printed_range.first_print.sitting_date,
                    printed_range.last_print.sitting_date,
                    printed_range.sitting_count,
                )
                for printed_range in membership_data.ranges
            ],
        )
        for membership_data in membership_datas
    ] == [
        (
            0,
            _ELECTION_YEAR_1955,
            False,
            [(date(1958, 6, 10), _TERM_1955_LAST_SITTING_DATE, 2)],
        ),
        (
            0,
            _ELECTION_YEAR_1959,
            False,
            [(_TERM_1959_FIRST_SITTING_DATE, date(1960, 2, 2), 2)],
        ),
    ]


def test_a_first_parliament_range_from_1964_to_1966_gets_a_1963_entry_marked_as_continued(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_sittings(
        monkeypatch,
        [
            date(1964, 3, 3),
            _TERM_1963_LAST_SITTING_DATE,
            date(1965, 12, 8),
            date(1966, 2, 1),
        ],
    )
    minister = _get_range(_PRIME_MINISTER, date(1964, 3, 3), date(1966, 2, 1), 4)

    first_parliament, assembly = (
        office_service._get_person_printed_ranges_membership_datas(
            _get_membership(30, 1),
            [minister],
            list(_LEGISLATIVE_ASSEMBLIES),
            None,  # type: ignore[arg-type]
        )
    )

    assert (
        first_parliament.parliament_number,
        first_parliament.legislative_assembly_election_year,
        first_parliament.is_continued_into_parliament_1,
        [printed_range.sitting_count for printed_range in first_parliament.ranges],
    ) == (1, None, False, [2])
    assert (
        assembly.parliament_number,
        assembly.legislative_assembly_election_year,
        assembly.is_continued_into_parliament_1,
        [printed_range.sitting_count for printed_range in assembly.ranges],
    ) == (0, _ELECTION_YEAR_1963, True, [2])


def test_a_range_wholly_inside_one_term_makes_no_attendance_read(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = _patch_sittings(monkeypatch, [])
    minister = _get_range(_PRIME_MINISTER, date(1960, 1, 4), date(1962, 5, 7), 40)

    membership_datas = office_service._get_person_printed_ranges_membership_datas(
        _get_membership(7, 0),
        [minister],
        list(_LEGISLATIVE_ASSEMBLIES),
        None,  # type: ignore[arg-type]
    )

    assert [
        (membership_data.legislative_assembly_election_year, membership_data.ranges)
        for membership_data in membership_datas
    ] == [(_ELECTION_YEAR_1959, [minister])]
    assert calls == []


def test_a_range_that_starts_between_terms_raises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_sittings(monkeypatch, [])
    minister = _get_range(_PRIME_MINISTER, date(1959, 5, 1), date(1960, 2, 2), 4)

    with pytest.raises(LegislativeAssemblySittingOutsideTermsException):
        office_service._get_person_printed_ranges_membership_datas(
            _get_membership(7, 0),
            [minister],
            list(_LEGISLATIVE_ASSEMBLIES),
            None,  # type: ignore[arg-type]
        )
