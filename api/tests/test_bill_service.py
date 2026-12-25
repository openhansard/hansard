from datetime import date, datetime
from typing import Optional

import pytest
from sqlmodel import Session

from database.act import Act
from database.act_history_entry import ActHistoryEntry
from database.bill import Bill
from database.bill_key import BillKey
from database.bill_report import BillReport
from database.bill_report_speaker import BillReportSpeaker
from database.bill_stage_line import BillStageLine
from database.person import Person
from database.report import Report
from database.select_committee_report import SelectCommitteeReport
from database.select_committee_report_bill import SelectCommitteeReportBill
from database.speaker import Speaker
from enums import (
    ActHistoryEntryKind,
    BillReportRole,
    BillStage,
    ReportType,
    SpeechKind,
)
from middleware import bill as bill_middleware
from middleware import select_committee_report as select_committee_report_middleware
from middleware import takedown
from middleware.repealed_act import RepealedAct
from schemas.act import ActEntryBillData
from schemas.bill import GetPersonBillsResponse, PersonBillData
from services import act as act_service
from services import bill as bill_service

_BILL_ID = 1
_OTHER_BILL_ID = 2
_LAPSED_BILL_ID = 3
_ACT_ID = 1
_SSO_CODE = "ITA1947"
_REPEALED_SSO_CODE = "CPCR1955"
_MEMBER_A_ID = 10
_MEMBER_B_ID = 20
_PERSON_A_ID = 1
_PERSON_B_ID = 2
_PAGE = 1
_PAGE_SIZE = 20
_BILL_REPORT_KEYS = ("r1", "r2", "r3", "r4")


def _get_report(row_id: int, report_key: str, sitting_date: datetime) -> Report:
    return Report(
        id=row_id,
        volume_number=1,
        parliament_number=1,
        sitting_date=sitting_date,
        speech_number=1,
        title=f"title of {report_key}",
        report_id=report_key + "#",
        report_type=ReportType.BILL,
        report_version="1",
    )


def _get_speaker_row(
    row_id: int, speaker_id: int, report_key: str, speech_count: int
) -> BillReportSpeaker:
    return BillReportSpeaker(
        id=row_id,
        speech_count=speech_count,
        printed_speaker="Mr Member",
        sprs_report_id=report_key + "#",
        speaker_id=speaker_id,
    )


class _World:
    def __init__(self, monkeypatch: pytest.MonkeyPatch):
        self.report_key_to_report = {
            "r1": _get_report(1, "r1", datetime(2020, 1, 1)),
            "r2": _get_report(2, "r2", datetime(2020, 2, 1)),
            "r3": _get_report(3, "r3", datetime(2020, 3, 1)),
            "r4": _get_report(4, "r4", datetime(2019, 12, 1)),
            "r5": _get_report(5, "r5", datetime(2020, 5, 1)),
            "r6": _get_report(6, "r6", datetime(2019, 7, 1)),
            "r7": _get_report(7, "r7", datetime(2019, 6, 1)),
        }
        self.bill_reports = [
            BillReport(
                id=1, role=BillReportRole.READING, bill_id=_BILL_ID, report_id=1
            ),
            BillReport(
                id=2, role=BillReportRole.READING, bill_id=_BILL_ID, report_id=2
            ),
            BillReport(
                id=3, role=BillReportRole.READING, bill_id=_BILL_ID, report_id=3
            ),
            BillReport(
                id=4,
                role=BillReportRole.BUDGET_DEBATE,
                bill_id=_BILL_ID,
                report_id=4,
            ),
            BillReport(
                id=5, role=BillReportRole.READING, bill_id=_OTHER_BILL_ID, report_id=5
            ),
            BillReport(
                id=6, role=BillReportRole.READING, bill_id=_LAPSED_BILL_ID, report_id=6
            ),
            BillReport(
                id=7, role=BillReportRole.READING, bill_id=_LAPSED_BILL_ID, report_id=7
            ),
        ]
        self.speaker_rows = [
            _get_speaker_row(1, _MEMBER_A_ID, "r1", 2),
            _get_speaker_row(2, _MEMBER_A_ID, "r5", 7),
            _get_speaker_row(3, _MEMBER_B_ID, "r2", 3),
            _get_speaker_row(4, _MEMBER_B_ID, "r4", 5),
        ]
        self.stage_lines = [
            BillStageLine(
                id=1,
                stage=BillStage.FIRST_READING,
                printed_text="first reading printed text",
                ordinal=1,
                sprs_report_id="r1#",
            ),
            BillStageLine(
                id=2,
                stage=BillStage.SECOND_READING_ORDER,
                printed_text="second reading printed text",
                ordinal=1,
                sprs_report_id="r2#",
            ),
            BillStageLine(
                id=3,
                stage=BillStage.FIRST_READING,
                printed_text="lapsed first reading printed text",
                ordinal=1,
                sprs_report_id="r7#",
            ),
        ]
        self.passed_bill_id_calls: list[list[int]] = []
        self.excluded_report_ids_passed: dict[str, list[int]] = {}
        self._monkeypatch = monkeypatch
        self._stub_reads()
        self.take_down()

    def take_down(self, *report_keys: str) -> None:
        taken_down_report_ids = [
            self.report_key_to_report[report_key].id for report_key in report_keys
        ]
        self._monkeypatch.setattr(
            takedown, "_TAKEN_DOWN_REPORT_SLUGS", list(report_keys)
        )
        self._monkeypatch.setattr(
            bill_service,
            "get_taken_down_report_ids",
            lambda session: taken_down_report_ids,
        )
        self._monkeypatch.setattr(
            act_service,
            "get_taken_down_report_ids",
            lambda session: taken_down_report_ids,
        )

    def _stub_reads(self) -> None:
        world = self

        def _get_report_by_row_id(row_id: int) -> Report:
            for report in world.report_key_to_report.values():
                if report.id == row_id:
                    return report
            raise AssertionError

        def _get_report_by_sprs_report_id(sprs_report_id: str) -> Report:
            return world.report_key_to_report[sprs_report_id.rstrip("#")]

        class _FakeReport:
            def __init__(self, session: Session):
                pass

            def get_by_ids(self, report_ids: list[int]) -> list[Report]:
                return [
                    report
                    for report in world.report_key_to_report.values()
                    if report.id in report_ids
                ]

        class _FakeBillKey:
            def __init__(self, session: Session):
                pass

            def get_all_by_bill_ids(self, bill_ids: list[int]) -> list[BillKey]:
                return [
                    BillKey(
                        id=bill_id,
                        act_count=1,
                        bill_key={_BILL_ID: "r1#", _LAPSED_BILL_ID: "r7#"}.get(
                            bill_id, "r5#"
                        ),
                        bill_id=bill_id,
                    )
                    for bill_id in bill_ids
                ]

        class _FakeBill:
            def __init__(self, session: Session):
                pass

            def get_by_ids(self, bill_ids: list[int]) -> list[Bill]:
                return [
                    Bill(
                        id=bill_id,
                        title=f"bill {bill_id}",
                        first_sitting_date=datetime(2019, 12, 1),
                        last_sitting_date=datetime(2020, 3, 1),
                        is_passed=bill_id != _LAPSED_BILL_ID,
                        passed_bill_id=_BILL_ID if bill_id == _LAPSED_BILL_ID else None,
                    )
                    for bill_id in bill_ids
                ]

            def get_all_by_passed_bill_ids(
                self, passed_bill_ids: list[int]
            ) -> list[Bill]:
                world.passed_bill_id_calls.append(passed_bill_ids)
                if _BILL_ID not in passed_bill_ids:
                    return []
                return self.get_by_ids([_LAPSED_BILL_ID])

        class _FakeBillReport:
            def __init__(self, session: Session):
                pass

            def get_all_by_bill_ids_excluding_report_ids(
                self, bill_ids: list[int], excluded_report_ids: list[int]
            ) -> list[BillReport]:
                world.excluded_report_ids_passed["bill_report_by_bill_ids"] = (
                    excluded_report_ids
                )
                return [
                    bill_report
                    for bill_report in world.bill_reports
                    if bill_report.bill_id in bill_ids
                    and bill_report.report_id not in excluded_report_ids
                ]

            def get_all_by_sprs_report_ids_excluding_report_ids(
                self, sprs_report_ids: list[str], excluded_report_ids: list[int]
            ) -> list[BillReport]:
                world.excluded_report_ids_passed["bill_report_by_sprs_ids"] = (
                    excluded_report_ids
                )
                return [
                    bill_report
                    for bill_report in world.bill_reports
                    if _get_report_by_row_id(bill_report.report_id).report_id
                    in sprs_report_ids
                    and bill_report.report_id not in excluded_report_ids
                ]

        class _FakeBillReportSpeaker:
            def __init__(self, session: Session):
                pass

            def get_all_by_membership_ids_excluding_report_ids(
                self, membership_ids: list[int], excluded_report_ids: list[int]
            ) -> list[BillReportSpeaker]:
                world.excluded_report_ids_passed["speaker_row_by_membership_ids"] = (
                    excluded_report_ids
                )
                return [
                    speaker_row
                    for speaker_row in world.speaker_rows
                    if speaker_row.speaker_id in membership_ids
                    and _get_report_by_sprs_report_id(speaker_row.sprs_report_id).id
                    not in excluded_report_ids
                ]

        class _FakeBillStageLine:
            def __init__(self, session: Session):
                pass

            def get_all_by_sprs_report_ids_excluding_report_ids(
                self, sprs_report_ids: list[str], excluded_report_ids: list[int]
            ) -> list[BillStageLine]:
                world.excluded_report_ids_passed["stage_line_by_sprs_ids"] = (
                    excluded_report_ids
                )
                return [
                    stage_line
                    for stage_line in world.stage_lines
                    if stage_line.sprs_report_id in sprs_report_ids
                    and _get_report_by_sprs_report_id(stage_line.sprs_report_id).id
                    not in excluded_report_ids
                ]

        class _FakeActHistoryEntry:
            def __init__(self, session: Session):
                pass

            def get_all_by_act_id(self, act_id: int) -> list[ActHistoryEntry]:
                return [
                    ActHistoryEntry(
                        id=1,
                        ordinal=1,
                        printed_law_number="1",
                        printed_title="Income Tax Act",
                        kind=ActHistoryEntryKind.ACT,
                        act_id=_ACT_ID,
                        bill_id=_BILL_ID,
                    )
                ]

            def get_all_dated_by_bill_ids(
                self, bill_ids: list[int]
            ) -> list[ActHistoryEntry]:
                return []

        class _FakeAct:
            def __init__(self, session: Session):
                pass

            def get_by_sso_code(self, sso_code: str) -> Act:
                return Act(id=_ACT_ID, sso_code=_SSO_CODE, title="Income Tax Act")

        class _FakeSpeech:
            def __init__(self, session: Session):
                pass

            def get_all_by_report_ids_and_membership_ids_and_kind(
                self, report_ids: list[int], membership_ids: list[int], kind: SpeechKind
            ) -> list:
                return []

        class _FakePerson:
            def __init__(self, session: Session):
                pass

            def get(self, person_id: int) -> Person:
                return Person(id=person_id, canonical_name=f"Person {person_id}")

        class _FakeMembership:
            def __init__(self, session: Session):
                pass

            def get_all_by_person_id(self, person_id: int) -> list[Speaker]:
                membership_id = {
                    _PERSON_A_ID: _MEMBER_A_ID,
                    _PERSON_B_ID: _MEMBER_B_ID,
                }[person_id]
                return [Speaker(id=membership_id)]  # type: ignore[call-arg]

        class _FakeSelectCommitteeReportBill:
            def __init__(self, session: Session):
                pass

            def get_all_by_bill_ids(
                self, bill_ids: list[int]
            ) -> list[SelectCommitteeReportBill]:
                return []

        class _FakeSelectCommitteeReport:
            def __init__(self, session: Session):
                pass

            def get_by_ids(
                self, select_committee_report_ids: list[int]
            ) -> list[SelectCommitteeReport]:
                return []

        monkeypatch = self._monkeypatch
        monkeypatch.setattr(bill_middleware, "CRUDReport", _FakeReport)
        monkeypatch.setattr(bill_middleware, "CRUDBillKey", _FakeBillKey)
        monkeypatch.setattr(bill_middleware, "CRUDBill", _FakeBill)
        monkeypatch.setattr(act_service, "CRUDBill", _FakeBill)
        monkeypatch.setattr(bill_middleware, "CRUDSpeech", _FakeSpeech)
        for module in (bill_service, bill_middleware):
            monkeypatch.setattr(module, "CRUDBillReport", _FakeBillReport)
        monkeypatch.setattr(
            bill_service, "CRUDBillReportSpeaker", _FakeBillReportSpeaker
        )
        for module in (act_service, bill_middleware):
            monkeypatch.setattr(module, "CRUDBillStageLine", _FakeBillStageLine)
        monkeypatch.setattr(act_service, "CRUDActHistoryEntry", _FakeActHistoryEntry)
        monkeypatch.setattr(act_service, "CRUDAct", _FakeAct)
        monkeypatch.setattr(
            select_committee_report_middleware,
            "CRUDSelectCommitteeReportBill",
            _FakeSelectCommitteeReportBill,
        )
        monkeypatch.setattr(
            select_committee_report_middleware,
            "CRUDSelectCommitteeReport",
            _FakeSelectCommitteeReport,
        )
        monkeypatch.setattr(bill_service, "CRUDPerson", _FakePerson)
        monkeypatch.setattr(bill_service, "CRUDMembership", _FakeMembership)

    def get_act_bill(self) -> ActEntryBillData:
        bill = act_service.get_act(_SSO_CODE, Session()).entries[0].bill
        assert bill is not None
        return bill

    def get_person_bills(self, person_id: int) -> GetPersonBillsResponse:
        return bill_service.get_person_bills(person_id, _PAGE, _PAGE_SIZE, Session())


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch) -> _World:
    return _World(monkeypatch)


def _get_stages(world: _World) -> list[BillStage]:
    return [stage for report in world.get_act_bill().reports for stage in report.stages]


def test_a_visible_key_report_is_served_as_the_bill_key(world: _World) -> None:
    assert world.get_act_bill().bill_key == "r1"


def test_a_taken_down_report_leaves_a_bills_reports(world: _World) -> None:
    world.take_down("r2")

    reports = world.get_act_bill().reports

    assert [report.report_slug for report in reports] == ["r4", "r1", "r3"]


def test_the_reads_of_a_bill_receive_the_taken_down_report_ids(
    world: _World,
) -> None:
    world.take_down("r2", "r4")

    world.get_act_bill()

    assert world.excluded_report_ids_passed == {
        "bill_report_by_bill_ids": [2, 4],
        "stage_line_by_sprs_ids": [2, 4],
    }


def test_a_taken_down_report_leaves_its_stage_lines_out(world: _World) -> None:
    world.take_down("r1")

    assert _get_stages(world) == [BillStage.SECOND_READING_ORDER]


def test_the_reads_of_a_persons_bills_receive_the_taken_down_report_ids(
    world: _World,
) -> None:
    world.take_down("r2", "r4")

    world.get_person_bills(_PERSON_B_ID)

    assert world.excluded_report_ids_passed["speaker_row_by_membership_ids"] == [2, 4]
    assert world.excluded_report_ids_passed["bill_report_by_sprs_ids"] == [2, 4]
    assert world.excluded_report_ids_passed["bill_report_by_bill_ids"] == [2, 4]


def test_a_stage_line_stays_while_its_report_is_visible(world: _World) -> None:
    assert _get_stages(world) == [
        BillStage.FIRST_READING,
        BillStage.SECOND_READING_ORDER,
    ]


def _set_same_day_reports(
    world: _World,
    report_key_to_printed_place: dict[str, Optional[int]],
    report_key_to_stages: dict[str, list[BillStage]],
) -> None:
    for report_key, printed_place in report_key_to_printed_place.items():
        report = world.report_key_to_report[report_key]
        report.sitting_date = datetime(2020, 4, 1)
        report.printed_place = printed_place
    stage_rows = [
        (report_key, stage)
        for report_key, stages in report_key_to_stages.items()
        for stage in stages
    ]
    world.stage_lines = [
        BillStageLine(
            id=row_id,
            stage=stage,
            printed_text="printed text",
            ordinal=row_id,
            sprs_report_id=report_key + "#",
        )
        for row_id, (report_key, stage) in enumerate(stage_rows, start=1)
    ]


def _get_act_report_slugs(world: _World) -> list[str]:
    return [report.report_slug for report in world.get_act_bill().reports]


def test_same_day_reports_follow_their_printed_place(world: _World) -> None:
    _set_same_day_reports(world, {"r1": 3, "r2": 1, "r3": 2}, {})

    assert _get_act_report_slugs(world) == ["r4", "r2", "r3", "r1"]


def test_same_day_unplaced_reports_follow_their_stages(world: _World) -> None:
    _set_same_day_reports(
        world,
        {"r1": None, "r2": None, "r3": None, "r4": None},
        {
            "r1": [BillStage.THIRD_READING],
            "r2": [BillStage.THIRD_READING_ORDER],
            "r4": [BillStage.SECOND_READING_AGREED],
        },
    )

    assert _get_act_report_slugs(world) == ["r3", "r4", "r2", "r1"]


def test_a_same_day_report_takes_its_earliest_stage(world: _World) -> None:
    _set_same_day_reports(
        world,
        {"r1": None, "r2": None, "r3": None},
        {
            "r1": [BillStage.SECOND_READING_AGREED, BillStage.THIRD_READING],
            "r2": [BillStage.SECOND_READING_ORDER],
            "r3": [BillStage.FIRST_READING],
        },
    )

    assert _get_act_report_slugs(world) == ["r4", "r3", "r2", "r1"]


def test_a_same_day_unplaced_report_follows_the_placed_ones(world: _World) -> None:
    _set_same_day_reports(
        world,
        {"r1": None, "r2": 9, "r3": 4},
        {"r1": [BillStage.FIRST_READING]},
    )

    assert _get_act_report_slugs(world) == ["r4", "r3", "r2", "r1"]


def test_two_unplaced_first_readings_keep_report_id_order(world: _World) -> None:
    _set_same_day_reports(
        world,
        {"r1": None, "r2": None},
        {"r1": [BillStage.FIRST_READING], "r2": [BillStage.FIRST_READING]},
    )
    world.report_key_to_report["r1"].speech_number = 23_137
    world.report_key_to_report["r2"].speech_number = 33

    assert _get_act_report_slugs(world) == ["r4", "r3", "r1", "r2"]


def test_a_persons_bill_reports_keep_the_same_day_order(world: _World) -> None:
    _set_same_day_reports(world, {"r1": 2, "r2": 1}, {})
    world.speaker_rows = [
        _get_speaker_row(1, _MEMBER_A_ID, "r1", 2),
        _get_speaker_row(2, _MEMBER_A_ID, "r2", 3),
    ]

    reports = world.get_person_bills(_PERSON_A_ID).bills[0].reports

    assert [report.report_slug for report in reports] == ["r2", "r1"]


def _get_member_b_bill(world: _World) -> PersonBillData:
    return world.get_person_bills(_PERSON_B_ID).bills[0]


def test_member_counts_leave_out_a_taken_down_report_and_keep_each_role_apart(
    world: _World,
) -> None:
    both_visible = _get_member_b_bill(world)
    assert both_visible.reading_speech_count == 3
    assert both_visible.budget_debate_speech_count == 5

    world.take_down("r4")
    reading_only = _get_member_b_bill(world)
    assert reading_only.reading_speech_count == 3
    assert reading_only.budget_debate_speech_count == 0

    world.take_down("r2")
    budget_only = _get_member_b_bill(world)
    assert budget_only.reading_speech_count == 0
    assert budget_only.budget_debate_speech_count == 5


@pytest.mark.parametrize(
    "taken_down_report_keys, expected_bill_key",
    [
        ((), "r1"),
        (("r1",), "r2"),
        (("r1", "r2"), "r3"),
        (("r1", "r2", "r3"), "r4"),
    ],
)
def test_the_bill_key_moves_to_the_next_visible_reading_report(
    world: _World, taken_down_report_keys: tuple[str, ...], expected_bill_key: str
) -> None:
    world.take_down(*taken_down_report_keys)

    assert world.get_act_bill().bill_key == expected_bill_key


@pytest.mark.parametrize("taken_down_report_key", _BILL_REPORT_KEYS)
def test_no_served_bill_key_is_the_slug_of_a_taken_down_report(
    world: _World, taken_down_report_key: str
) -> None:
    world.take_down(taken_down_report_key)

    bill_key_from_act = world.get_act_bill().bill_key
    bill_keys_from_person_bills = [
        person_bill.bill_key
        for person_bill in world.get_person_bills(_PERSON_B_ID).bills
    ]

    assert bill_key_from_act != taken_down_report_key
    assert bill_keys_from_person_bills == [bill_key_from_act]


def test_a_bill_with_every_report_taken_down_is_absent(world: _World) -> None:
    world.take_down(*_BILL_REPORT_KEYS)

    assert (
        bill_middleware.get_bill_id_to_visible_bill([_BILL_ID], [1, 2, 3, 4], Session())
        == {}
    )
    assert world.get_person_bills(_PERSON_B_ID).total_count == 0
    act_entries = act_service.get_act(_SSO_CODE, Session()).entries
    assert [entry.bill for entry in act_entries] == [None]
    assert [entry.bill_link_source for entry in act_entries] == [None]


def test_person_bills_count_only_bills_with_a_visible_member_row(
    world: _World,
) -> None:
    assert world.get_person_bills(_PERSON_A_ID).total_count == 2

    world.take_down("r5")
    assert world.get_person_bills(_PERSON_A_ID).total_count == 1

    world.take_down("r1", "r5")
    person_bills = world.get_person_bills(_PERSON_A_ID)
    assert person_bills.total_count == 0
    assert person_bills.bills == []


def test_an_act_off_the_statute_book_lists_its_bills_newest_first(
    world: _World, monkeypatch: pytest.MonkeyPatch
) -> None:
    class _FakeActWithoutRow:
        def __init__(self, session: Session):
            pass

        def get_by_sso_code(self, sso_code: str) -> None:
            return None

    class _FakeDatedBill:
        def __init__(self, session: Session):
            pass

        def get_by_ids(self, bill_ids: list[int]) -> list[Bill]:
            return [
                Bill(
                    id=bill_id,
                    title=f"bill {bill_id}",
                    first_sitting_date=datetime(2019 + bill_id, 1, 1),
                    last_sitting_date=datetime(2019 + bill_id, 6, 1),
                    is_passed=True,
                )
                for bill_id in bill_ids
            ]

    repealed_act = RepealedAct(
        sso_code=_REPEALED_SSO_CODE,
        title="Criminal Procedure Code",
        repeal_status="Repealed",
        repeal_date=date(2011, 1, 2),
        sso_url="https://sso.agc.gov.sg/Act/CPCR1955/Repealed/20110102",
        commencement_date=None,
        commencement_law_number=None,
        bill_ids=[_BILL_ID, _OTHER_BILL_ID],
    )
    monkeypatch.setattr(act_service, "CRUDAct", _FakeActWithoutRow)
    monkeypatch.setattr(bill_middleware, "CRUDBill", _FakeDatedBill)
    monkeypatch.setattr(
        act_service,
        "get_validated_repealed_act",
        lambda sso_code, session: repealed_act,
    )

    act = act_service.get_act(_REPEALED_SSO_CODE, Session())

    assert (act.title, act.repeal_status, act.sso_url) == (
        repealed_act.title,
        repealed_act.repeal_status,
        repealed_act.sso_url,
    )
    assert (act.entries, act.bill) == ([], None)
    assert [bill.bill_key for bill in act.bills] == ["r5", "r1"]


def test_a_bill_that_lapsed_travels_with_the_bill_that_passed(world: _World) -> None:
    lapsed_bills = world.get_act_bill().lapsed_bills

    assert [lapsed_bill.bill_key for lapsed_bill in lapsed_bills] == ["r7"]
    assert [report.report_slug for report in lapsed_bills[0].reports] == ["r7", "r6"]
    assert lapsed_bills[0].is_passed is False
    assert not hasattr(lapsed_bills[0], "lapsed_bills")


def test_a_lapsed_bill_keeps_its_own_first_reading_stage(world: _World) -> None:
    lapsed_bill = world.get_act_bill().lapsed_bills[0]

    assert [report.stages for report in lapsed_bill.reports] == [
        [BillStage.FIRST_READING],
        [],
    ]


def test_a_taken_down_report_leaves_a_lapsed_bills_reports(world: _World) -> None:
    world.take_down("r7")

    lapsed_bills = world.get_act_bill().lapsed_bills

    assert [report.report_slug for report in lapsed_bills[0].reports] == ["r6"]
    assert lapsed_bills[0].bill_key == "r6"


def test_a_lapsed_bill_with_every_report_taken_down_is_left_out(
    world: _World,
) -> None:
    world.take_down("r6", "r7")

    assert world.get_act_bill().lapsed_bills == []


def test_the_reads_of_a_lapsed_bill_receive_the_taken_down_report_ids(
    world: _World,
) -> None:
    world.take_down("r2", "r6")

    world.get_act_bill()

    assert world.excluded_report_ids_passed == {
        "bill_report_by_bill_ids": [2, 6],
        "stage_line_by_sprs_ids": [2, 6],
    }


def test_an_act_page_reads_the_lapsed_bills_of_every_bill_in_one_query(
    world: _World,
) -> None:
    world.get_act_bill()

    assert world.passed_bill_id_calls == [[_BILL_ID]]
