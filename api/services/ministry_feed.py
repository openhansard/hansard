from datetime import date

from sqlmodel import Session

from database.report import Report
from exceptions.office import OfficeMinistryNotFoundException
from middleware.ministry_report import (
    get_ministry_report_ids,
    get_newest_reports,
    get_validated_ministry_page,
)
from settings import settings
from utils.atom_feed import AtomEntry, get_atom_feed_xml
from utils.page_address import (
    get_ministry_feed_path,
    get_ministry_path,
    get_report_path,
)
from utils.preview_tags import get_page_title
from utils.report_slug import get_report_slug
from utils.report_title import get_whitespace_collapsed_title
from utils.report_type_label import get_report_type_label
from utils.singapore_date import get_singapore_noon
from utils.site_address import SITE_NAME, URL_SEPARATOR
from utils.sitting_date import get_sitting_date_label

_MAX_FEED_REPORTS = 100
_FIRST_SITTING_DATE_OF_ARCHIVE = date(1955, 4, 22)
_SUMMARY_SEPARATOR = ". "
_NO_SUBTITLE = ""

_FEED_TITLE_PREFIX = "Questions to "
_FEED_SUBTITLE = "The newest 100 reports in the Official Report with questions put to this ministry. Includes written answers. Open Hansard is unofficial."


def _get_entry_summary(report: Report) -> str:
    subtitle = get_whitespace_collapsed_title(report.subtitle or _NO_SUBTITLE)
    return _SUMMARY_SEPARATOR.join(
        [
            get_report_type_label(report.report_type),
            get_sitting_date_label(report.sitting_date.date()),
            *([subtitle] if subtitle != _NO_SUBTITLE else []),
        ]
    )


def _get_entry(report: Report, site_origin: str) -> AtomEntry:
    report_url = f"{site_origin}{get_report_path(get_report_slug(report.report_id))}"
    return AtomEntry(
        url=report_url,
        title=get_whitespace_collapsed_title(report.title),
        link_url=report_url,
        published_at=get_singapore_noon(report.sitting_date.date()),
        summary=_get_entry_summary(report),
        is_summary_html=False,
    )


def get_ministry_feed_title(ministry_name: str) -> str:
    return f"{_FEED_TITLE_PREFIX}{ministry_name}"


def get_ministry_page_slug(ministry_slug: str, session: Session) -> str:
    return get_validated_ministry_page(ministry_slug, session).slug


def get_ministry_feed(ministry_slug: str, session: Session) -> str:
    if settings.site_url is None:
        raise OfficeMinistryNotFoundException
    site_origin = settings.site_url.rstrip(URL_SEPARATOR)
    ministry_page = get_validated_ministry_page(ministry_slug, session)
    reports = get_newest_reports(
        get_ministry_report_ids(ministry_page, session), _MAX_FEED_REPORTS, 0, session
    )
    newest_sitting_date = (
        reports[0].sitting_date.date() if reports else _FIRST_SITTING_DATE_OF_ARCHIVE
    )
    return get_atom_feed_xml(
        feed_url=f"{site_origin}{get_ministry_feed_path(ministry_page.slug)}",
        page_url=f"{site_origin}{get_ministry_path(ministry_page.slug)}",
        title=get_page_title(get_ministry_feed_title(ministry_page.name)),
        subtitle=_FEED_SUBTITLE,
        author_name=SITE_NAME,
        updated_at=get_singapore_noon(newest_sitting_date),
        entries=[_get_entry(report, site_origin) for report in reports],
    )
