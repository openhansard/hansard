from datetime import datetime
from typing import Optional

import pytest
from sqlmodel import Session

from database.bill import Bill
from database.bill_report import BillReport
from database.person import Person
from database.put_forward import PutForward
from database.report import Report
from database.speaker import Speaker
from enums import BillReportRole, PutForwardKind, PutForwardRole, ReportType
from exceptions.person import PersonNotFoundException
from schemas.put_forward import PersonPutForwardData
from services import put_forward as put_forward_service

_MINISTER_ID = 1
_STAND_IN_ID = 2
_BACKBENCHER_ID = 3
_CO_SIGNER_ID = 4
_OTHER_CO_SIGNER_ID = 5
_NOTHING_ID = 6
_MISSING_PERSON_ID = 99
_PERSON_NAMES = {
    _MINISTER_ID: "Minister Name",
    _STAND_IN_ID: "Stand In",
    _BACKBENCHER_ID: "Back Bencher",
    _CO_SIGNER_ID: "Co Signer",
    _OTHER_CO_SIGNER_ID: "Other Co Signer",
    _NOTHING_ID: "No Thing",
}
_MEMBERSHIP_OFFSET = 100
_BILL_ID = 1
_OTHER_BILL_ID = 2
_ON_BEHALF_OF = "the Minister for Law"


def _get_membership_id(person_id: int) -> int:
    return person_id + _MEMBERSHIP_OFFSET


def _get_report(row_id: int, report_key: str, sitting_date: datetime) -> Report:
    return Report(
        id=row_id,
        volume_number=1,
        parliament_number=14,
        sitting_date=sitting_date,
        speech_number=1,
        title=f"title of {report_key}",
        report_id=report_key + "#",
        report_type=ReportType.BILL,
        report_version="1",
    )


def _get_put_forward(
    row_id: int,
    kind: PutForwardKind,
    role: PutForwardRole,
    report_key: str,
    person_id: Optional[int],
    ordinal: int = 1,
    on_behalf_of: Optional[str] = None,
) -> PutForward:
    return PutForward(
        id=row_id,
        kind=kind,
        role=role,
        on_behalf_of=on_behalf_of,
        ordinal=ordinal,
        sprs_report_id=report_key + "#",
        speaker_id=None if person_id is None else _get_membership_id(person_id),
    )


class _World:
    def __init__(self, monkeypatch: pytest.MonkeyPatch):
        self.reports = [
            _get_report(1, "bill-first-a", datetime(2024, 1, 10)),
            _get_report(2, "bill-second-a", datetime(2024, 2, 10)),
            _get_report(3, "bill-first-b", datetime(2024, 3, 10)),
            _get_report(4, "bill-second-b", datetime(2024, 4, 10)),
            _get_report(5, "motion", datetime(2023, 5, 10)),
            _get_report(6, "adjournment", datetime(2025, 6, 10)),
        ]
        self.bills = [
            Bill(
                id=_BILL_ID,
                title="Bill A",
                first_sitting_date=datetime(2024, 1, 10),
                last_sitting_date=datetime(2024, 2, 10),
                is_passed=True,
            ),
            Bill(
                id=_OTHER_BILL_ID,
                title="Bill B",
                first_sitting_date=datetime(2024, 3, 10),
                last_sitting_date=datetime(2024, 4, 10),
                is_passed=True,
            ),
        ]
        self.bill_reports = [
            BillReport(
                id=1, role=BillReportRole.READING, bill_id=_BILL_ID, report_id=1
            ),
            BillReport(
                id=2, role=BillReportRole.READING, bill_id=_BILL_ID, report_id=2
            ),
            BillReport(
                id=3, role=BillReportRole.READING, bill_id=_OTHER_BILL_ID, report_id=3
            ),
            BillReport(
                id=4, role=BillReportRole.READING, bill_id=_OTHER_BILL_ID, report_id=4
            ),
        ]
        self.put_forwards = [
            _get_put_forward(
                1,
                PutForwardKind.BILL,
                PutForwardRole.MOVER,
                "bill-first-a",
                _MINISTER_ID,
                on_behalf_of=_ON_BEHALF_OF,
            ),
            _get_put_forward(
                2,
                PutForwardKind.BILL,
                PutForwardRole.STAND_IN,
                "bill-first-a",
                _STAND_IN_ID,
                on_behalf_of=_ON_BEHALF_OF,
            ),
            _get_put_forward(
                3,
                PutForwardKind.BILL,
                PutForwardRole.SECOND_READING_MOVER,
                "bill-second-a",
                _STAND_IN_ID,
            ),
            _get_put_forward(
                4,
                PutForwardKind.BILL,
                PutForwardRole.MOVER,
                "bill-first-b",
                _STAND_IN_ID,
            ),
            _get_put_forward(
                5,
                PutForwardKind.BILL,
                PutForwardRole.SECOND_READING_MOVER,
                "bill-second-b",
                _STAND_IN_ID,
            ),
            _get_put_forward(
                6,
                PutForwardKind.MOTION,
                PutForwardRole.MOVER,
                "motion",
                _BACKBENCHER_ID,
            ),
            _get_put_forward(
                7,
                PutForwardKind.MOTION,
                PutForwardRole.ALSO_NAMED,
                "motion",
                _CO_SIGNER_ID,
                ordinal=9,
            ),
            _get_put_forward(
                8,
                PutForwardKind.MOTION,
                PutForwardRole.ALSO_NAMED,
                "motion",
                _OTHER_CO_SIGNER_ID,
                ordinal=9,
            ),
            _get_put_forward(
                9,
                PutForwardKind.ADJOURNMENT_MATTER,
                PutForwardRole.MOVER,
                "adjournment",
                _BACKBENCHER_ID,
            ),
        ]
        self.excluded_report_ids_passed: dict[str, list[int]] = {}
        self._monkeypatch = monkeypatch
        self._stub_reads()
        self.take_down()

    def take_down(self, *report_keys: str) -> None:
        taken_down_report_ids = [
            report.id
            for report in self.reports
            if report.report_id.rstrip("#") in report_keys
        ]
        self._monkeypatch.setattr(
            put_forward_service,
            "get_taken_down_report_ids",
            lambda session: taken_down_report_ids,
        )

    def _stub_reads(self) -> None:
        world = self

        def _get_sprs_report_id(report_id: int) -> str:
            return next(
                report.report_id for report in world.reports if report.id == report_id
            )

        class _FakePerson:
            def __init__(self, session: Session):
                pass

            def get(self, person_id: int) -> Optional[Person]:
                if person_id not in _PERSON_NAMES:
                    return None
                return Person(id=person_id, canonical_name=_PERSON_NAMES[person_id])

            def get_by_ids(self, person_ids: list[int]) -> list[Person]:
                return [
                    Person(id=person_id, canonical_name=_PERSON_NAMES[person_id])
                    for person_id in person_ids
                ]

        class _FakeMembership:
            def __init__(self, session: Session):
                pass

            def get_all_by_person_id(self, person_id: int) -> list[Speaker]:
                return [Speaker(id=_get_membership_id(person_id))]  # type: ignore[call-arg]

            def get_by_ids(self, membership_ids: list[int]) -> list[Speaker]:
                return [
                    Speaker(
                        id=membership_id,
                        person_id=membership_id - _MEMBERSHIP_OFFSET,
                    )  # type: ignore[call-arg]
                    for membership_id in membership_ids
                ]

        class _FakePutForward:
            def __init__(self, session: Session):
                pass

            def get_all_by_membership_ids_excluding_report_ids(
                self, membership_ids: list[int], excluded_report_ids: list[int]
            ) -> list[PutForward]:
                world.excluded_report_ids_passed["by_membership_ids"] = (
                    excluded_report_ids
                )
                return [
                    put_forward
                    for put_forward in world.put_forwards
                    if put_forward.speaker_id in membership_ids
                    and _get_report_row_id(put_forward.sprs_report_id)
                    not in excluded_report_ids
                ]

            def get_all_by_sprs_report_ids_excluding_report_ids(
                self, sprs_report_ids: list[str], excluded_report_ids: list[int]
            ) -> list[PutForward]:
                return [
                    put_forward
                    for put_forward in world.put_forwards
                    if put_forward.sprs_report_id in sprs_report_ids
                    and _get_report_row_id(put_forward.sprs_report_id)
                    not in excluded_report_ids
                ]

        def _get_report_row_id(sprs_report_id: str) -> int:
            return next(
                report.id
                for report in world.reports
                if report.report_id == sprs_report_id
            )

        class _FakeReport:
            def __init__(self, session: Session):
                pass

            def get_all_by_report_ids(self, report_ids: list[str]) -> list[Report]:
                return [
                    report for report in world.reports if report.report_id in report_ids
                ]

            def get_by_ids(self, report_ids: list[int]) -> list[Report]:
                return [report for report in world.reports if report.id in report_ids]

        class _FakeBillReport:
            def __init__(self, session: Session):
                pass

            def get_all_by_sprs_report_ids_excluding_report_ids(
                self, sprs_report_ids: list[str], excluded_report_ids: list[int]
            ) -> list[BillReport]:
                return [
                    bill_report
                    for bill_report in world.bill_reports
                    if _get_sprs_report_id(bill_report.report_id) in sprs_report_ids
                    and bill_report.report_id not in excluded_report_ids
                ]

            def get_all_by_bill_ids_excluding_report_ids(
                self, bill_ids: list[int], excluded_report_ids: list[int]
            ) -> list[BillReport]:
                return [
                    bill_report
                    for bill_report in world.bill_reports
                    if bill_report.bill_id in bill_ids
                    and bill_report.report_id not in excluded_report_ids
                ]

        class _FakeBill:
            def __init__(self, session: Session):
                pass

            def get_by_ids(self, bill_ids: list[int]) -> list[Bill]:
                return [bill for bill in world.bills if bill.id in bill_ids]

        monkeypatch = self._monkeypatch
        monkeypatch.setattr(put_forward_service, "CRUDPerson", _FakePerson)
        monkeypatch.setattr(put_forward_service, "CRUDMembership", _FakeMembership)
        monkeypatch.setattr(put_forward_service, "CRUDPutForward", _FakePutForward)
        monkeypatch.setattr(put_forward_service, "CRUDReport", _FakeReport)
        monkeypatch.setattr(put_forward_service, "CRUDBillReport", _FakeBillReport)
        monkeypatch.setattr(put_forward_service, "CRUDBill", _FakeBill)

    def get_person_put_forward(self, person_id: int) -> list[PersonPutForwardData]:
        return put_forward_service.get_person_put_forward(
            person_id, Session()
        ).put_forward


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch) -> _World:
    return _World(monkeypatch)


def _get_names(people: list) -> list[str]:
    return [person.person_name for person in people]


def test_a_person_with_nothing_put_forward_gets_an_empty_list(world: _World) -> None:
    assert world.get_person_put_forward(_NOTHING_ID) == []


def test_an_unknown_person_is_not_found(world: _World) -> None:
    with pytest.raises(PersonNotFoundException):
        world.get_person_put_forward(_MISSING_PERSON_ID)


def test_a_bill_row_takes_the_bills_title_and_its_first_reading_report(
    world: _World,
) -> None:
    row = world.get_person_put_forward(_MINISTER_ID)[0]

    assert (row.title, row.report_slug) == ("Bill A", "bill-first-a")


def test_a_minister_with_a_stand_in_keeps_the_credit_without_the_printed_words(
    world: _World,
) -> None:
    rows = world.get_person_put_forward(_MINISTER_ID)

    assert [(row.role, row.on_behalf_of) for row in rows] == [
        (PutForwardRole.MOVER, None)
    ]


def test_a_stand_in_row_names_the_minister_credited(world: _World) -> None:
    stand_in_row = next(
        row
        for row in world.get_person_put_forward(_STAND_IN_ID)
        if row.role == PutForwardRole.STAND_IN
    )

    assert stand_in_row.minister is not None
    assert stand_in_row.minister.person_name == _PERSON_NAMES[_MINISTER_ID]
    assert stand_in_row.minister.person_slug == "minister-name"
    assert stand_in_row.on_behalf_of == _ON_BEHALF_OF


def test_a_second_reading_mover_is_never_listed_on_their_own_page(
    world: _World,
) -> None:
    roles = [row.role for row in world.get_person_put_forward(_STAND_IN_ID)]

    assert PutForwardRole.SECOND_READING_MOVER not in roles


def test_a_different_second_reading_mover_is_named_on_the_presenters_row(
    world: _World,
) -> None:
    row = world.get_person_put_forward(_MINISTER_ID)[0]

    assert row.second_reading_mover is not None
    assert row.second_reading_mover.person_name == _PERSON_NAMES[_STAND_IN_ID]


def test_a_second_reading_mover_who_is_the_presenter_gets_no_note(
    world: _World,
) -> None:
    row = next(
        row
        for row in world.get_person_put_forward(_STAND_IN_ID)
        if row.report_slug == "bill-first-b"
    )

    assert row.second_reading_mover is None


def test_a_motion_in_several_names_lists_the_others_on_the_movers_row(
    world: _World,
) -> None:
    row = next(
        row
        for row in world.get_person_put_forward(_BACKBENCHER_ID)
        if row.kind == PutForwardKind.MOTION
    )

    assert _get_names(row.also_named) == ["Co Signer", "Other Co Signer"]
    assert row.mover is None


def test_a_person_only_named_on_a_motion_gets_the_mover_and_the_other_names(
    world: _World,
) -> None:
    row = world.get_person_put_forward(_CO_SIGNER_ID)[0]

    assert row.role == PutForwardRole.ALSO_NAMED
    assert row.mover is not None
    assert row.mover.person_name == _PERSON_NAMES[_BACKBENCHER_ID]
    assert _get_names(row.also_named) == ["Other Co Signer"]


def test_rows_come_newest_first(world: _World) -> None:
    rows = world.get_person_put_forward(_BACKBENCHER_ID)

    assert [row.report_slug for row in rows] == ["adjournment", "motion"]


def test_a_taken_down_report_leaves_its_rows_out(world: _World) -> None:
    world.take_down("adjournment")

    rows = world.get_person_put_forward(_BACKBENCHER_ID)

    assert [row.report_slug for row in rows] == ["motion"]


def test_a_taken_down_second_reading_report_leaves_the_note_out(
    world: _World,
) -> None:
    world.take_down("bill-second-a")

    row = world.get_person_put_forward(_MINISTER_ID)[0]

    assert row.second_reading_mover is None


def test_the_read_of_a_persons_rows_receives_the_taken_down_report_ids(
    world: _World,
) -> None:
    world.take_down("motion", "adjournment")

    world.get_person_put_forward(_BACKBENCHER_ID)

    assert world.excluded_report_ids_passed["by_membership_ids"] == [5, 6]
