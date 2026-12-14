from sqlmodel import Session

from crud.report import CRUDReport
from database.report import Report
from exceptions.office import OfficeMinistryNotFoundException
from middleware.ministry_page import (
    MinistryPage,
    MinistryPageKind,
    get_ministry_page_by_slug,
    get_ministry_page_ministry_ids,
    get_ministry_page_reading,
)
from middleware.takedown import get_taken_down_report_ids


# NOTE: the same page reading as GET /offices/ministries/{ministry_slug}, so a folded former name answers for its chain head; an office and a portfolio have no questions put to them
def get_validated_ministry_page(ministry_slug: str, session: Session) -> MinistryPage:
    ministry_page = get_ministry_page_by_slug(
        get_ministry_page_reading(session), ministry_slug
    )
    if ministry_page.kind != MinistryPageKind.MINISTRY:
        raise OfficeMinistryNotFoundException
    return ministry_page


# NOTE: the set the ministry page's Search link returns (_get_ministry_report_ids in services/search.py), so a change to it belongs there too
def get_ministry_report_ids(ministry_page: MinistryPage, session: Session) -> list[int]:
    return CRUDReport(
        session
    ).get_all_ids_by_report_put_to_ministry_ids_excluding_report_ids(
        get_ministry_page_ministry_ids(
            get_ministry_page_reading(session), ministry_page
        ),
        get_taken_down_report_ids(session),
    )


# NOTE: the one read of the newest reports, shared by the list endpoint and the feed, so the feed's items are the list's first rows
def get_newest_reports(
    report_ids: list[int], limit: int, offset: int, session: Session
) -> list[Report]:
    newest_report_ids = CRUDReport(session).get_all_ids_by_ids(
        report_ids, limit=limit, offset=offset
    )
    report_id_to_report = {
        report.id: report
        for report in CRUDReport(session).get_by_ids(newest_report_ids)
    }
    return [report_id_to_report[report_id] for report_id in newest_report_ids]
