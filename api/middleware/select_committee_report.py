from sqlmodel import Session

from crud.select_committee_report import CRUDSelectCommitteeReport
from crud.select_committee_report_bill import CRUDSelectCommitteeReportBill
from database.select_committee_report import SelectCommitteeReport


def get_bill_id_to_select_committee_reports(
    bill_ids: list[int], session: Session
) -> dict[int, list[SelectCommitteeReport]]:
    report_bills = CRUDSelectCommitteeReportBill(session).get_all_by_bill_ids(bill_ids)
    report_id_to_bill_ids: dict[int, list[int]] = {}
    for report_bill in report_bills:
        report_id_to_bill_ids.setdefault(
            report_bill.select_committee_report_id, []
        ).append(report_bill.bill_id)
    bill_id_to_reports: dict[int, list[SelectCommitteeReport]] = {}
    for report in CRUDSelectCommitteeReport(session).get_by_ids(
        sorted(report_id_to_bill_ids)
    ):
        for bill_id in report_id_to_bill_ids[report.id]:
            bill_id_to_reports.setdefault(bill_id, []).append(report)
    return bill_id_to_reports
