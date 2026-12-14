from sqlmodel import Session

from crud.division import CRUDDivision
from crud.speech import CRUDSpeech
from middleware.ministry_report import (
    get_ministry_report_ids,
    get_newest_reports,
    get_validated_ministry_page,
)
from schemas.office import GetMinistryReportsResponse, MinistryReportData
from utils.report_slug import get_report_slug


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
                subtitle=report.subtitle or "",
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
