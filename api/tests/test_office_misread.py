from datetime import datetime, timedelta, timezone
from typing import Optional

import pytest
from sqlmodel import Session

from database.attendance_office import AttendanceOffice
from database.office_printed_range import OfficePrintedRange
from enums import AttendanceOfficeSource, OfficeClass, OfficeMisreadNeighbourSide
from schemas.office import MinistryReferenceData, OfficeMisreadData
from services import office as office_service

_PRIME_MINISTER = "Prime Minister"
_PRIME_MINISTDR = "Prime Ministdr"
_MINISTER_OF_STATE_FOR_COMMUNICATIONS = "Minister of State for Communications"
_ACTING_GOVERNMENT_WHIP = (
    "Minister of State for Communications, and Acting Government Whip"
)
_DEPUTY_PRIME_MINISTER = "Deputy Prime Minister and Leader of the House"
_DEPUTY_PRIME_MINSTER = "Deputy Prime Minster and Leader of the House"
_SECOND_MINISTER_FOR_DEFENCE = (
    "Minister for Communications and Information, Second Minister for Defence "
    "and Second Minister for National Development"
)
_SECOND_MINISTER_FOR_DGENCE = (
    "Minister for Communications and Information, Second Minister for Dgence "
    "and Second Minister for National Development"
)
_NATIONAL_DEVELOPMENT = "Minister for National Development"
_NRATIONAL_DEVELOPMENT = "Minister for Nrational Development"
_MINISTER_FOR_CULTURE = "Parliamentary Secretary to the Minister for Culture"
_LOWER_CASE_MINISTER_FOR_CULTURE = "Parliamentary Secretary to the minister for Culture"
_MINISTER_FOR_LABOUR = "Minister for Labour"
_MINISTER_FOR_LABOUR_WITH_STRAY_MARKS = "Minister for Labour. :"
_FIRST_SITTING_DATE = datetime(1985, 1, 1)


def _get_printed_range(
    printed_range_index: int, office_printed: str, sitting_count: int
) -> OfficePrintedRange:
    sitting_date = _FIRST_SITTING_DATE + timedelta(days=printed_range_index)
    return OfficePrintedRange(
        id=printed_range_index,
        office_printed=office_printed,
        office_class=OfficeClass.MINISTER,
        sitting_count=sitting_count,
        first_sitting_date=sitting_date,
        last_sitting_date=sitting_date,
        speaker_id=1,
        first_attendance_office_id=printed_range_index,
        last_attendance_office_id=printed_range_index,
    )


def _get_attendance_office(attendance_office_id: int) -> AttendanceOffice:
    return AttendanceOffice(
        id=attendance_office_id,
        office_printed="",
        entry_line_printed="",
        source=AttendanceOfficeSource.AFTER_CONSTITUENCY_BRACKET,
        extracted_at=datetime(2026, 11, 1, tzinfo=timezone.utc),
        attendance_id=attendance_office_id,
    )


def _get_ministries(*names: str) -> list[MinistryReferenceData]:
    return [
        MinistryReferenceData(id=ministry_id, name=name)
        for ministry_id, name in enumerate(names)
    ]


def _get_misreads(
    monkeypatch: pytest.MonkeyPatch,
    office_printed_sitting_counts: list[tuple[str, int]],
    office_printed_to_ministries: dict[str, list[MinistryReferenceData]],
) -> list[Optional[OfficeMisreadData]]:
    office_printed_to_sitting_count: dict[str, int] = {}
    for office_printed, sitting_count in office_printed_sitting_counts:
        office_printed_to_sitting_count[office_printed] = (
            office_printed_to_sitting_count.get(office_printed, 0) + sitting_count
        )

    class FakeCRUDOfficePrintedRange:
        def __init__(self, session: Session):
            self.session = session

        def get_office_printed_to_sitting_count(self) -> dict[str, int]:
            return office_printed_to_sitting_count

    monkeypatch.setattr(
        office_service, "CRUDOfficePrintedRange", FakeCRUDOfficePrintedRange
    )
    printed_ranges = [
        _get_printed_range(printed_range_index, office_printed, sitting_count)
        for printed_range_index, (office_printed, sitting_count) in enumerate(
            office_printed_sitting_counts
        )
    ]
    printed_range_datas = office_service._get_printed_range_datas(
        printed_ranges,
        {
            printed_range.id: _get_attendance_office(printed_range.id)
            for printed_range in printed_ranges
        },
        office_printed_to_ministries,
        office_service._get_word_to_sitting_count(None),  # type: ignore[arg-type]
        [],
        {},
    )
    return [printed_range_data.misread for printed_range_data in printed_range_datas]


def test_lee_kuan_yews_prime_ministdr_gets_the_title_both_neighbours_print(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    misreads = _get_misreads(
        monkeypatch,
        [(_PRIME_MINISTER, 400), (_PRIME_MINISTDR, 1), (_PRIME_MINISTER, 300)],
        {},
    )

    assert misreads == [
        None,
        OfficeMisreadData(
            neighbour_office_printed=_PRIME_MINISTER,
            neighbour_side=OfficeMisreadNeighbourSide.BOTH,
        ),
        None,
    ]


def test_a_one_sitting_acting_office_is_not_a_misread(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    communications = _get_ministries("Communications")
    misreads = _get_misreads(
        monkeypatch,
        [
            (_MINISTER_OF_STATE_FOR_COMMUNICATIONS, 40),
            (_ACTING_GOVERNMENT_WHIP, 1),
            (_MINISTER_OF_STATE_FOR_COMMUNICATIONS, 30),
            ("Acting Minister for Labour and Government Whip", 50),
        ],
        {
            _MINISTER_OF_STATE_FOR_COMMUNICATIONS: communications,
            _ACTING_GOVERNMENT_WHIP: communications,
        },
    )

    assert misreads[1] is None


def test_a_correct_title_between_two_misreads_is_not_a_misread(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    misreads = _get_misreads(
        monkeypatch,
        [
            (_DEPUTY_PRIME_MINSTER, 2),
            (_DEPUTY_PRIME_MINISTER, 1),
            (_DEPUTY_PRIME_MINSTER, 2),
            (_DEPUTY_PRIME_MINISTER, 200),
        ],
        {},
    )

    assert misreads[1] is None


def test_a_misread_at_the_start_of_a_membership_gets_the_title_after_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ministries = _get_ministries(
        "Communications and Information", "Defence", "National Development"
    )
    misreads = _get_misreads(
        monkeypatch,
        [(_SECOND_MINISTER_FOR_DGENCE, 1), (_SECOND_MINISTER_FOR_DEFENCE, 40)],
        {
            _SECOND_MINISTER_FOR_DGENCE: ministries,
            _SECOND_MINISTER_FOR_DEFENCE: ministries,
        },
    )

    assert misreads == [
        OfficeMisreadData(
            neighbour_office_printed=_SECOND_MINISTER_FOR_DEFENCE,
            neighbour_side=OfficeMisreadNeighbourSide.AFTER,
        ),
        None,
    ]


def test_a_misread_at_the_end_of_a_membership_gets_the_title_before_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    national_development = _get_ministries("National Development")
    misreads = _get_misreads(
        monkeypatch,
        [(_NATIONAL_DEVELOPMENT, 60), (_NRATIONAL_DEVELOPMENT, 1)],
        {
            _NATIONAL_DEVELOPMENT: national_development,
            _NRATIONAL_DEVELOPMENT: national_development,
        },
    )

    assert misreads == [
        None,
        OfficeMisreadData(
            neighbour_office_printed=_NATIONAL_DEVELOPMENT,
            neighbour_side=OfficeMisreadNeighbourSide.BEFORE,
        ),
    ]


def test_a_title_word_that_lost_its_capital_is_a_misread(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    culture = _get_ministries("Culture")
    misreads = _get_misreads(
        monkeypatch,
        [
            (_MINISTER_FOR_CULTURE, 30),
            (_LOWER_CASE_MINISTER_FOR_CULTURE, 1),
            (_MINISTER_FOR_CULTURE, 30),
        ],
        {
            _MINISTER_FOR_CULTURE: culture,
            _LOWER_CASE_MINISTER_FOR_CULTURE: culture,
        },
    )

    assert misreads[1] == OfficeMisreadData(
        neighbour_office_printed=_MINISTER_FOR_CULTURE,
        neighbour_side=OfficeMisreadNeighbourSide.BOTH,
    )


def test_stray_punctuation_around_correct_words_is_not_a_misread(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    misreads = _get_misreads(
        monkeypatch,
        [
            (_MINISTER_FOR_LABOUR, 30),
            (_MINISTER_FOR_LABOUR_WITH_STRAY_MARKS, 1),
            (_MINISTER_FOR_LABOUR, 30),
        ],
        {},
    )

    assert misreads[1] is None
