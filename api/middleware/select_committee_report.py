from sqlmodel import Session

from crud.select_committee_report import CRUDSelectCommitteeReport
from crud.select_committee_report_bill import CRUDSelectCommitteeReportBill
from schemas.select_committee_report import SelectCommitteeReportData
from utils.select_committee_report_url import get_select_committee_report_url


def get_bill_id_to_select_committee_reports(
    bill_ids: list[int], session: Session
) -> dict[int, list[SelectCommitteeReportData]]:
    report_bills = CRUDSelectCommitteeReportBill(session).get_all_by_bill_ids(bill_ids)
    report_id_to_bill_ids: dict[int, list[int]] = {}
    for report_bill in report_bills:
        report_id_to_bill_ids.setdefault(
            report_bill.select_committee_report_id, []
        ).append(report_bill.bill_id)
    bill_id_to_reports: dict[int, list[SelectCommitteeReportData]] = {}
    for report in CRUDSelectCommitteeReport(session).get_by_ids(
        sorted(report_id_to_bill_ids)
    ):
        for bill_id in report_id_to_bill_ids[report.id]:
            bill_id_to_reports.setdefault(bill_id, []).append(
                SelectCommitteeReportData(
                    parliament_report_id=report.parliament_report_id,
                    presentation_date=report.presentation_date,
                    pdf_url=get_select_committee_report_url(
                        report.parliament_report_id
                    ),
                )
            )
    return bill_id_to_reports
