from datetime import date, datetime
from enum import StrEnum
from typing import Optional
from urllib.parse import quote

from sqlmodel import Session

from crud.act import CRUDAct
from crud.budget_report import CRUDBudgetReport
from crud.legislative_assembly import CRUDLegislativeAssembly
from crud.person import CRUDPerson
from crud.report import CRUDReport
from enums import BudgetReportKind
from exceptions.sitemap import SitemapNotFoundException
from middleware.ministry_page import get_ministry_page_reading
from middleware.repealed_act import get_sso_code_to_repealed_act
from middleware.takedown import (
    get_taken_down_report_id_candidates,
    get_taken_down_report_ids,
)
from settings import settings
from utils.legislature_key import (
    get_legislative_assembly_key,
    get_parliament_key,
    get_seated_parliament_numbers,
)
from utils.page_address import get_budget_head_path
from utils.person_slug import get_person_slug
from utils.report_slug import get_report_slug
from utils.site_address import (
    ACT_PATH_PREFIX,
    BUDGET_PATH_PREFIX,
    MINISTRY_PATH_PREFIX,
    PERSON_PATH_PREFIX,
    REPORT_PATH_PREFIX,
    SEATS_PATH_PREFIX,
    SITTING_PATH_PREFIX,
    URL_SEPARATOR,
)
from utils.sitemap_xml import SitemapUrl, get_sitemap_index_xml, get_urlset_xml

SITEMAP_INDEX_FILE_NAME = "sitemap.xml"
_MAX_URLS_PER_FILE = 20_000
_PAGE_PATHS = (
    "/",
    "/people",
    "/sittings",
    "/acts",
    "/ministries",
    "/organisations",
    "/divisions",
    "/about/ai-assistants",
    "/about/coverage",
    "/about/how-parliament-works",
    "/about/policies",
)
# NOTE: the last day a change rewrote every report page, when the breadcrumb's last item took the report heading; the next change that rewrites every report page moves this date on
_REPORT_PAGES_LAST_REWRITTEN_DATE = date(2026, 12, 12)
# NOTE: the last day a change rewrote every person page, when person descriptions gained report years; the next change that rewrites every person page moves this date on
_PERSON_PAGES_LAST_REWRITTEN_DATE = date(2026, 12, 7)
# NOTE: a crawler obeys only the most specific group that names it, so the fetchers a person sends, which these groups name, may open /search while other crawlers may not
_ROBOTS_TXT_LINES = (
    "User-agent: *",
    "Disallow: /search",
    "Allow: /",
    "",
    "User-agent: ChatGPT-User",
    "Allow: /",
    "",
    "User-agent: Claude-User",
    "Allow: /",
    "",
    "User-agent: Perplexity-User",
    "Allow: /",
)

# NOTE: replaced whole and never mutated, so a request thread never reads a half-written answer
_cached_file_name_to_xml: Optional[dict[str, str]] = None


class _SitemapKind(StrEnum):
    PAGES = "pages"
    SITTINGS = "sittings"
    PEOPLE = "people"
    ACTS = "acts"
    MINISTRIES = "ministries"
    BUDGETS = "budgets"
    REPORTS = "reports"


def _get_person_page_last_modified_date(last_sitting_date: Optional[datetime]) -> date:
    if last_sitting_date is None:
        return _PERSON_PAGES_LAST_REWRITTEN_DATE
    return max(last_sitting_date.date(), _PERSON_PAGES_LAST_REWRITTEN_DATE)


# NOTE: the Seats pages sit in the pages file because none has an API record of its own; /seats is left out, because it shows the latest Parliament's page
def _get_seats_paths(
    legislative_assembly_election_years: list[int], parliament_numbers: list[int]
) -> list[str]:
    return [
        *[
            f"{SEATS_PATH_PREFIX}{get_legislative_assembly_key(election_year)}"
            for election_year in sorted(legislative_assembly_election_years)
        ],
        *[
            f"{SEATS_PATH_PREFIX}{get_parliament_key(parliament_number)}"
            for parliament_number in get_seated_parliament_numbers(parliament_numbers)
        ],
    ]


def _get_kind_to_sitemap_urls(
    site_origin: str, session: Session
) -> dict[_SitemapKind, list[SitemapUrl]]:
    taken_down_report_id_candidates = get_taken_down_report_id_candidates()
    sitting_dates = CRUDReport(session).get_all_sitting_dates()
    persons = CRUDPerson(session).get_all()
    person_id_to_last_sitting_date = CRUDReport(
        session
    ).get_person_id_to_last_sitting_date_not_in_report_ids(
        taken_down_report_id_candidates
    )
    acts = CRUDAct(session).get_all()
    sso_code_to_repealed_act = get_sso_code_to_repealed_act(session)
    ministry_pages = get_ministry_page_reading(session).ministry_pages
    taken_down_report_ids = get_taken_down_report_ids(session)
    financial_years = CRUDBudgetReport(
        session
    ).get_all_financial_years_excluding_report_ids(taken_down_report_ids)
    budget_head_reports = CRUDBudgetReport(
        session
    ).get_all_by_kind_and_is_on_account_distinct_on_financial_year_and_head_code_excluding_report_ids(
        BudgetReportKind.HEAD_DEBATE, False, taken_down_report_ids
    )
    report_id_to_sitting_date = CRUDReport(
        session
    ).get_report_id_to_sitting_date_with_text_not_in_report_ids(
        taken_down_report_id_candidates
    )
    seats_paths = _get_seats_paths(
        [
            legislative_assembly.election_year
            for legislative_assembly in CRUDLegislativeAssembly(session).get_all()
        ],
        list(CRUDReport(session).get_parliament_number_to_first_sitting_date()),
    )
    return {
        _SitemapKind.PAGES: [
            SitemapUrl(f"{site_origin}{page_path}", None)
            for page_path in [*_PAGE_PATHS, *seats_paths]
        ],
        _SitemapKind.SITTINGS: [
            SitemapUrl(
                f"{site_origin}{SITTING_PATH_PREFIX}{sitting_date.date().isoformat()}",
                sitting_date.date(),
            )
            for sitting_date in sitting_dates
        ],
        _SitemapKind.PEOPLE: [
            SitemapUrl(
                f"{site_origin}{PERSON_PATH_PREFIX}{person.id}-{get_person_slug(person.canonical_name)}",
                _get_person_page_last_modified_date(
                    person_id_to_last_sitting_date.get(person.id)
                ),
            )
            for person in persons
        ],
        _SitemapKind.ACTS: [
            SitemapUrl(
                f"{site_origin}{ACT_PATH_PREFIX}{quote(sso_code, safe='')}", None
            )
            for sso_code in [*[act.sso_code for act in acts], *sso_code_to_repealed_act]
        ],
        _SitemapKind.MINISTRIES: [
            SitemapUrl(
                f"{site_origin}{MINISTRY_PATH_PREFIX}{quote(ministry_page.slug, safe='')}",
                None,
            )
            for ministry_page in ministry_pages
        ],
        _SitemapKind.BUDGETS: [
            *[
                SitemapUrl(f"{site_origin}{BUDGET_PATH_PREFIX}{financial_year}", None)
                for financial_year in financial_years
            ],
            *[
                SitemapUrl(
                    f"{site_origin}{get_budget_head_path(budget_report.financial_year, budget_report.head_code)}",
                    None,
                )
                for budget_report in budget_head_reports
                if budget_report.head_code is not None
            ],
        ],
        _SitemapKind.REPORTS: [
            SitemapUrl(
                f"{site_origin}{REPORT_PATH_PREFIX}{quote(get_report_slug(report_id), safe='')}",
                max(sitting_date.date(), _REPORT_PAGES_LAST_REWRITTEN_DATE),
            )
            for report_id, sitting_date in report_id_to_sitting_date.items()
        ],
    }


def _get_uncached_file_name_to_xml(site_url: str, session: Session) -> dict[str, str]:
    site_origin = site_url.rstrip(URL_SEPARATOR)
    file_name_to_xml: dict[str, str] = {}
    for kind, sitemap_urls in _get_kind_to_sitemap_urls(site_origin, session).items():
        for file_index, first_url_index in enumerate(
            range(0, len(sitemap_urls), _MAX_URLS_PER_FILE)
        ):
            file_name_to_xml[f"sitemap-{kind}-{file_index + 1}.xml"] = get_urlset_xml(
                sitemap_urls[first_url_index : first_url_index + _MAX_URLS_PER_FILE]
            )
    file_name_to_xml[SITEMAP_INDEX_FILE_NAME] = get_sitemap_index_xml(
        [f"{site_origin}/{file_name}" for file_name in file_name_to_xml]
    )
    return file_name_to_xml


def fill_sitemap_cache(session: Session) -> None:
    global _cached_file_name_to_xml
    if settings.site_url is None:
        return
    _cached_file_name_to_xml = _get_uncached_file_name_to_xml(
        settings.site_url, session
    )


def get_sitemap_xml(file_name: str, session: Session) -> str:
    global _cached_file_name_to_xml
    if settings.site_url is None:
        raise SitemapNotFoundException
    cached_file_name_to_xml = _cached_file_name_to_xml
    if cached_file_name_to_xml is None:
        cached_file_name_to_xml = _get_uncached_file_name_to_xml(
            settings.site_url, session
        )
        _cached_file_name_to_xml = cached_file_name_to_xml
    xml = cached_file_name_to_xml.get(file_name)
    if xml is None:
        raise SitemapNotFoundException
    return xml


def get_sitemap_index(session: Session) -> str:
    return get_sitemap_xml(SITEMAP_INDEX_FILE_NAME, session)


def get_sitemap_file(file_stem: str, session: Session) -> str:
    return get_sitemap_xml(f"sitemap-{file_stem}.xml", session)


def get_robots_txt() -> str:
    if settings.site_url is None:
        return "\n".join(_ROBOTS_TXT_LINES) + "\n"
    return (
        "\n".join(
            [
                *_ROBOTS_TXT_LINES,
                "",
                f"Sitemap: {settings.site_url.rstrip(URL_SEPARATOR)}/{SITEMAP_INDEX_FILE_NAME}",
            ]
        )
        + "\n"
    )
