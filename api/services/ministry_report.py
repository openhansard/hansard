from sqlmodel import Session

from crud.division import CRUDDivision
from crud.report import CRUDReport
from crud.speech import CRUDSpeech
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
from schemas.office import GetMinistryReportsResponse, MinistryReportData
from utils.report_slug import get_report_slug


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


def get_ministry_reports(
    ministry_slug: str, page: int, page_size: int, session: Session
) -> GetMinistryReportsResponse:
    ministry_page = get_validated_ministry_page(ministry_slug, session)
    report_ids = get_ministry_report_ids(ministry_page, session)
    reports = get_newest_reports(
        report_ids, page_size + 1, (page - 1) * page_size, session
    )
    page_reports = reports[:page_size]
    report_id_to_paragraph_count = CRUDSpeech(
        session
    ).get_report_id_to_speech_count_by_report_ids(
        [report.id for report in page_reports]
    )
    sprs_report_id_to_division_count = CRUDDivision(
        session
    ).get_sprs_report_id_to_count_by_sprs_report_ids(
        [report.report_id for report in page_reports]
    )
    return GetMinistryReportsResponse(
        reports=[
            MinistryReportData(
                report_slug=get_report_slug(report.report_id),
                title=report.title,
                report_type=report.report_type,
                sitting_date=report.sitting_date.date(),
                parliament_number=report.parliament_number,
                paragraph_count=report_id_to_paragraph_count.get(report.id, 0),
                division_count=sprs_report_id_to_division_count.get(
                    report.report_id, 0
                ),
                is_text_available=report_id_to_paragraph_count.get(report.id, 0) > 0,
            )
            for report in page_reports
        ],
        page=page,
        page_size=page_size,
        has_next_page=len(reports) > page_size,
        total_count=len(report_ids),
    )
