from sqlmodel import Session

from crud.bill_report import CRUDBillReport
from crud.bill_report_speaker import CRUDBillReportSpeaker
from crud.membership import CRUDMembership
from crud.person import CRUDPerson
from database.bill_report_speaker import BillReportSpeaker
from database.person import Person
from enums import BillReportRole
from exceptions.person import PersonNotFoundException
from middleware.bill import (
    VisibleBill,
    get_bill_id_to_visible_bill,
    get_person_id_to_bill_id_to_speaker_rows,
    get_speaker_rows_without_chair_only_rows,
    get_sprs_report_id_to_bill_id,
    get_sprs_report_id_to_role,
)
from middleware.takedown import get_taken_down_report_ids
from schemas.bill import (
    GetPersonBillsResponse,
    PersonBillData,
    PersonBillReportData,
)
from utils.report_slug import get_report_slug


def _get_validated_person(person_id: int, session: Session) -> Person:
    person = CRUDPerson(session).get(person_id)
    if person is None:
        raise PersonNotFoundException
    return person


def _get_person_bill_report_sort_key(
    person_bill_report: PersonBillReportData,
) -> tuple[str, str]:
    return (
        person_bill_report.sitting_date.isoformat(),
        person_bill_report.report_slug,
    )


def _get_person_bill_reports(
    speaker_rows: list[BillReportSpeaker], visible_bill: VisibleBill
) -> list[PersonBillReportData]:
    sprs_report_ids = {speaker_row.sprs_report_id for speaker_row in speaker_rows}
    return sorted(
        [
            PersonBillReportData(
                report_slug=get_report_slug(report.report_id),
                sitting_date=report.sitting_date.date(),
                parliament_number=report.parliament_number,
                role=visible_bill.sprs_report_id_to_role[report.report_id],
            )
            for report in visible_bill.reports
            if report.report_id in sprs_report_ids
        ],
        key=_get_person_bill_report_sort_key,
    )


def _get_person_bill_sort_key(person_bill: PersonBillData) -> tuple[int, str]:
    return (-person_bill.last_sitting_date.toordinal(), person_bill.bill_key)


def get_person_bills(
    person_id: int, page: int, page_size: int, session: Session
) -> GetPersonBillsResponse:
    person = _get_validated_person(person_id, session)
    membership_ids = [
        membership.id
        for membership in CRUDMembership(session).get_all_by_person_id(person.id)
    ]
    taken_down_report_ids = get_taken_down_report_ids(session)
    all_speaker_rows = CRUDBillReportSpeaker(
        session
    ).get_all_by_membership_ids_excluding_report_ids(
        membership_ids, taken_down_report_ids
    )
    bill_ids = sorted(
        {
            bill_report.bill_id
            for bill_report in CRUDBillReport(
                session
            ).get_all_by_sprs_report_ids_excluding_report_ids(
                sorted(
                    {speaker_row.sprs_report_id for speaker_row in all_speaker_rows}
                ),
                taken_down_report_ids,
            )
        }
    )
    bill_id_to_visible_bill = get_bill_id_to_visible_bill(
        bill_ids, taken_down_report_ids, session
    )
    speaker_rows = get_speaker_rows_without_chair_only_rows(
        all_speaker_rows, bill_id_to_visible_bill, session
    )
    membership_id_to_person = {
        membership_id: person for membership_id in membership_ids
    }
    sprs_report_id_to_bill_id = get_sprs_report_id_to_bill_id(bill_id_to_visible_bill)
    sprs_report_id_to_role = get_sprs_report_id_to_role(bill_id_to_visible_bill)
    bill_id_to_reading_rows = get_person_id_to_bill_id_to_speaker_rows(
        speaker_rows,
        membership_id_to_person,
        sprs_report_id_to_bill_id,
        sprs_report_id_to_role,
        BillReportRole.READING,
    ).get(person.id, {})
    bill_id_to_budget_debate_rows = get_person_id_to_bill_id_to_speaker_rows(
        speaker_rows,
        membership_id_to_person,
        sprs_report_id_to_bill_id,
        sprs_report_id_to_role,
        BillReportRole.BUDGET_DEBATE,
    ).get(person.id, {})
    person_bills = []
    for bill_id in (
        bill_id_to_reading_rows.keys() | bill_id_to_budget_debate_rows.keys()
    ):
        visible_bill = bill_id_to_visible_bill[bill_id]
        reading_rows = bill_id_to_reading_rows.get(bill_id, [])
        budget_debate_rows = bill_id_to_budget_debate_rows.get(bill_id, [])
        person_bills.append(
            PersonBillData(
                bill_key=visible_bill.bill_key,
                title=visible_bill.bill.title,
                first_sitting_date=visible_bill.bill.first_sitting_date.date(),
                last_sitting_date=visible_bill.bill.last_sitting_date.date(),
                is_passed=visible_bill.bill.is_passed,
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
                reading_report_count=len(
                    {speaker_row.sprs_report_id for speaker_row in reading_rows}
                ),
                budget_debate_report_count=len(
                    {speaker_row.sprs_report_id for speaker_row in budget_debate_rows}
                ),
                reports=_get_person_bill_reports(
                    reading_rows + budget_debate_rows, visible_bill
                ),
            )
        )
    sorted_person_bills = sorted(person_bills, key=_get_person_bill_sort_key)
    return GetPersonBillsResponse(
        bills=sorted_person_bills[(page - 1) * page_size : page * page_size],
        page=page,
        page_size=page_size,
        has_next_page=len(sorted_person_bills) > page * page_size,
        total_count=len(sorted_person_bills),
    )
