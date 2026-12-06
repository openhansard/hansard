from datetime import datetime
from typing import Optional

from sqlmodel import Session

from crud.act import CRUDAct
from crud.act_history_entry import CRUDActHistoryEntry
from crud.bill_report_speaker import CRUDBillReportSpeaker
from crud.bill_stage_line import CRUDBillStageLine
from crud.repealed_act_entry import CRUDRepealedActEntry
from database.act import Act
from database.act_history_entry import ActHistoryEntry
from database.bill_report_speaker import BillReportSpeaker
from database.bill_stage_line import BillStageLine
from database.person import Person
from database.report import Report
from enums import BillReportRole
from exceptions.act import ActNotFoundException
from middleware.bill import (
    VisibleBill,
    get_bill_id_to_visible_bill,
    get_person_id_to_bill_id_to_speaker_rows,
    get_speaker_rows_without_chair_only_rows,
    get_sprs_report_id_to_bill_id,
    get_sprs_report_id_to_role,
)
from middleware.membership import get_membership_id_to_person
from middleware.select_committee_report import get_bill_id_to_select_committee_reports
from middleware.takedown import get_taken_down_report_ids
from schemas.act import (
    ActEntryBillData,
    ActEntryData,
    ActEntryReportData,
    ActPersonBillData,
    ActPersonData,
    ActSummaryData,
    GetActPeopleResponse,
    GetActResponse,
    GetAllActsResponse,
)
from schemas.select_committee_report import SelectCommitteeReportData
from utils.act_url import get_act_sso_url, get_repealed_act_sso_url
from utils.person_slug import get_person_slug
from utils.report_slug import get_report_slug

_REPEAL_STATUS_OPENING = "("
_REPEAL_STATUS_CLOSING = ")"


def _get_repeal_status(printed_title: str) -> str:
    printed_status = printed_title.rsplit(_REPEAL_STATUS_OPENING, 1)[-1]
    return printed_status.removesuffix(_REPEAL_STATUS_CLOSING)


def _get_validated_act(sso_code: str, session: Session) -> Act:
    act = CRUDAct(session).get_by_sso_code(sso_code)
    if act is None:
        raise ActNotFoundException
    return act


def get_all_acts(session: Session) -> GetAllActsResponse:
    return GetAllActsResponse(
        acts=[
            ActSummaryData(sso_code=act.sso_code, title=act.title)
            for act in CRUDAct(session).get_all()
        ]
    )


def _get_act_entry_report_sort_key(
    act_entry_report: ActEntryReportData,
) -> tuple[str, str, str]:
    return (
        act_entry_report.sitting_date.isoformat(),
        act_entry_report.report_type,
        act_entry_report.report_slug,
    )


def _get_act_entry_report_data(
    report: Report, stage_lines: list[BillStageLine]
) -> ActEntryReportData:
    return ActEntryReportData(
        report_slug=get_report_slug(report.report_id),
        title=report.title,
        report_type=report.report_type,
        sitting_date=report.sitting_date.date(),
        stages=list(dict.fromkeys(stage_line.stage for stage_line in stage_lines)),
    )


def _get_bill_ids(
    act_bill_id: Optional[int], entries: list[ActHistoryEntry]
) -> list[int]:
    return sorted(
        {
            bill_id
            for bill_id in [act_bill_id, *[entry.bill_id for entry in entries]]
            if bill_id is not None
        }
    )


def _get_bill_data(
    bill_id: Optional[int],
    bill_id_to_visible_bill: dict[int, VisibleBill],
    sprs_report_id_to_stage_lines: dict[str, list[BillStageLine]],
    bill_id_to_select_committee_reports: dict[int, list[SelectCommitteeReportData]],
) -> Optional[ActEntryBillData]:
    if bill_id is None:
        return None
    visible_bill = bill_id_to_visible_bill.get(bill_id)
    if visible_bill is None:
        return None
    return ActEntryBillData(
        bill_key=visible_bill.bill_key,
        title=visible_bill.bill.title,
        first_sitting_date=visible_bill.bill.first_sitting_date.date(),
        last_sitting_date=visible_bill.bill.last_sitting_date.date(),
        is_passed=visible_bill.bill.is_passed,
        bill_text_url=visible_bill.bill.bill_text_url,
        act_count=visible_bill.act_count,
        reports=sorted(
            [
                _get_act_entry_report_data(
                    report, sprs_report_id_to_stage_lines.get(report.report_id, [])
                )
                for report in visible_bill.reports
            ],
            key=_get_act_entry_report_sort_key,
        ),
        select_committee_reports=bill_id_to_select_committee_reports.get(bill_id, []),
    )


def get_act(sso_code: str, session: Session) -> GetActResponse:
    act = _get_validated_act(sso_code, session)
    entries = CRUDActHistoryEntry(session).get_all_by_act_id(act.id)
    taken_down_report_ids = get_taken_down_report_ids(session)
    bill_id_to_visible_bill = get_bill_id_to_visible_bill(
        _get_bill_ids(act.bill_id, entries), taken_down_report_ids, session
    )
    bill_id_to_select_committee_reports = get_bill_id_to_select_committee_reports(
        sorted(bill_id_to_visible_bill), session
    )
    sprs_report_ids = sorted(get_sprs_report_id_to_bill_id(bill_id_to_visible_bill))
    sprs_report_id_to_stage_lines: dict[str, list[BillStageLine]] = {}
    for stage_line in CRUDBillStageLine(
        session
    ).get_all_by_sprs_report_ids_excluding_report_ids(
        sprs_report_ids, taken_down_report_ids
    ):
        sprs_report_id_to_stage_lines.setdefault(stage_line.sprs_report_id, []).append(
            stage_line
        )
    entry_datas = []
    for entry in entries:
        bill_data = _get_bill_data(
            entry.bill_id,
            bill_id_to_visible_bill,
            sprs_report_id_to_stage_lines,
            bill_id_to_select_committee_reports,
        )
        entry_datas.append(
            ActEntryData(
                ordinal=entry.ordinal,
                kind=entry.kind,
                printed_title=entry.printed_title,
                printed_law_number=entry.printed_law_number,
                printed_bill_number=entry.printed_bill_number,
                first_reading_date=entry.first_reading_date,
                second_reading_date=entry.second_reading_date,
                third_reading_date=entry.third_reading_date,
                commencement_date=entry.commencement_date,
                bill_link_source=(
                    entry.bill_link_source if bill_data is not None else None
                ),
                bill=bill_data,
            )
        )
    act_bill_data = _get_bill_data(
        act.bill_id,
        bill_id_to_visible_bill,
        sprs_report_id_to_stage_lines,
        bill_id_to_select_committee_reports,
    )
    if act.repealed_act_entry_id is None:
        return GetActResponse(
            sso_code=act.sso_code,
            title=act.title,
            sso_url=get_act_sso_url(act.sso_code),
            repeal_status=None,
            entries=entry_datas,
            bill=act_bill_data,
        )
    repealed_act_entry_id_to_repealed_act_entry = {
        repealed_act_entry.id: repealed_act_entry
        for repealed_act_entry in CRUDRepealedActEntry(session).get_by_ids(
            [act.repealed_act_entry_id]
        )
    }
    repealed_act_entry = repealed_act_entry_id_to_repealed_act_entry[
        act.repealed_act_entry_id
    ]
    return GetActResponse(
        sso_code=act.sso_code,
        title=act.title,
        sso_url=get_repealed_act_sso_url(repealed_act_entry.link),
        repeal_status=_get_repeal_status(repealed_act_entry.printed_title),
        entries=entry_datas,
        bill=act_bill_data,
    )


def _get_visible_bill_sort_key(visible_bill: VisibleBill) -> tuple[datetime, str]:
    return (visible_bill.bill.first_sitting_date, visible_bill.bill_key)


def _get_act_person_sort_key(act_person: ActPersonData) -> tuple[int, str, int]:
    return (
        -act_person.bill_count,
        act_person.canonical_name.casefold(),
        act_person.person_id,
    )


def _get_act_person_data(
    person: Person,
    bill_id_to_reading_rows: dict[int, list[BillReportSpeaker]],
    bill_id_to_budget_debate_rows: dict[int, list[BillReportSpeaker]],
    bill_id_to_visible_bill: dict[int, VisibleBill],
) -> ActPersonData:
    visible_bills = sorted(
        [
            bill_id_to_visible_bill[bill_id]
            for bill_id in bill_id_to_reading_rows.keys()
            | bill_id_to_budget_debate_rows.keys()
        ],
        key=_get_visible_bill_sort_key,
    )
    act_person_bills = []
    for visible_bill in visible_bills:
        reading_rows = bill_id_to_reading_rows.get(visible_bill.bill.id, [])
        budget_debate_rows = bill_id_to_budget_debate_rows.get(visible_bill.bill.id, [])
        act_person_bills.append(
            ActPersonBillData(
                bill_key=visible_bill.bill_key,
                title=visible_bill.bill.title,
                act_count=visible_bill.act_count,
                printed_speakers=sorted(
                    {
                        speaker_row.printed_speaker
                        for speaker_row in reading_rows + budget_debate_rows
                    }
                ),
                reading_speech_count=sum(
                    speaker_row.speech_count for speaker_row in reading_rows
                ),
                budget_debate_speech_count=sum(
                    speaker_row.speech_count for speaker_row in budget_debate_rows
                ),
            )
        )
    return ActPersonData(
        person_id=person.id,
        person_slug=get_person_slug(person.canonical_name),
        canonical_name=person.canonical_name,
        bill_count=len(visible_bills),
        bills=act_person_bills,
    )


def get_act_people(
    sso_code: str, page: int, page_size: int, session: Session
) -> GetActPeopleResponse:
    act = _get_validated_act(sso_code, session)
    entries = CRUDActHistoryEntry(session).get_all_by_act_id(act.id)
    taken_down_report_ids = get_taken_down_report_ids(session)
    bill_id_to_visible_bill = get_bill_id_to_visible_bill(
        _get_bill_ids(act.bill_id, entries), taken_down_report_ids, session
    )
    sprs_report_id_to_bill_id = get_sprs_report_id_to_bill_id(bill_id_to_visible_bill)
    speaker_rows = get_speaker_rows_without_chair_only_rows(
        CRUDBillReportSpeaker(session).get_all_by_sprs_report_ids_excluding_report_ids(
            sorted(sprs_report_id_to_bill_id), taken_down_report_ids
        ),
        bill_id_to_visible_bill,
        session,
    )
    membership_id_to_person = get_membership_id_to_person(
        sorted({speaker_row.speaker_id for speaker_row in speaker_rows}), session
    )
    sprs_report_id_to_role = get_sprs_report_id_to_role(bill_id_to_visible_bill)
    person_id_to_bill_id_to_reading_rows = get_person_id_to_bill_id_to_speaker_rows(
        speaker_rows,
        membership_id_to_person,
        sprs_report_id_to_bill_id,
        sprs_report_id_to_role,
        BillReportRole.READING,
    )
    person_id_to_bill_id_to_budget_debate_rows = (
        get_person_id_to_bill_id_to_speaker_rows(
            speaker_rows,
            membership_id_to_person,
            sprs_report_id_to_bill_id,
            sprs_report_id_to_role,
            BillReportRole.BUDGET_DEBATE,
        )
    )
    person_id_to_person = {
        person.id: person for person in membership_id_to_person.values()
    }
    act_people = sorted(
        [
            _get_act_person_data(
                person_id_to_person[person_id],
                person_id_to_bill_id_to_reading_rows.get(person_id, {}),
                person_id_to_bill_id_to_budget_debate_rows.get(person_id, {}),
                bill_id_to_visible_bill,
            )
            for person_id in person_id_to_bill_id_to_reading_rows.keys()
            | person_id_to_bill_id_to_budget_debate_rows.keys()
        ],
        key=_get_act_person_sort_key,
    )
    return GetActPeopleResponse(
        people=act_people[(page - 1) * page_size : page * page_size],
        page=page,
        page_size=page_size,
        has_next_page=len(act_people) > page * page_size,
        total_count=len(act_people),
    )
