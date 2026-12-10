from datetime import date
from typing import Optional

from sqlmodel import Session

from crud.membership import CRUDMembership
from crud.person import CRUDPerson
from crud.person_redirect import CRUDPersonRedirect
from crud.report import CRUDReport
from crud.speech import CRUDSpeech
from database.person import Person
from database.report import Report
from exceptions.person import PersonNotFoundException
from middleware.takedown import get_taken_down_report_ids
from settings import settings
from utils.atom_feed import AtomEntry, get_atom_feed_xml
from utils.page_address import (
    get_person_feed_path,
    get_person_path,
    get_report_path,
    get_speech_path,
)
from utils.person_slug import get_person_slug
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
_NO_SPEECH_ANCHOR = ""
_NO_SUBTITLE = ""
_FEED_SUBTITLE = "TODO(astra): one line under the feed title. Facts: it lists the newest 100 reports in the Official Report that have a paragraph credited to this person, written answers included, so do not say spoke; it is not everything the member did (a Bill the person presents is absent until they have a paragraph in a report on it); Open Hansard is unofficial."


# NOTE: the same reports in the same order as All reports on the person page (get_person_reports in services/person.py), so a change to what that list holds belongs here too
def _get_listed_reports(
    report_ids_with_speech: list[int], session: Session
) -> list[Report]:
    listed_report_ids = set(report_ids_with_speech).difference(
        get_taken_down_report_ids(session)
    )
    newest_report_ids = CRUDReport(session).get_all_ids_by_ids(
        list(listed_report_ids), limit=_MAX_FEED_REPORTS, offset=0
    )
    report_id_to_report = {
        report.id: report
        for report in CRUDReport(session).get_by_ids(newest_report_ids)
    }
    return [report_id_to_report[report_id] for report_id in newest_report_ids]


def _get_entry_summary(report: Report) -> str:
    subtitle = get_whitespace_collapsed_title(report.subtitle or _NO_SUBTITLE)
    return _SUMMARY_SEPARATOR.join(
        [
            get_report_type_label(report.report_type),
            get_sitting_date_label(report.sitting_date.date()),
            *([subtitle] if subtitle != _NO_SUBTITLE else []),
        ]
    )


def _get_entry(
    report: Report, first_speech_ordinal: int, site_origin: str
) -> AtomEntry:
    report_slug = get_report_slug(report.report_id)
    return AtomEntry(
        url=f"{site_origin}{get_report_path(report_slug)}",
        title=get_whitespace_collapsed_title(report.title),
        link_url=f"{site_origin}{get_speech_path(report_slug, first_speech_ordinal, _NO_SPEECH_ANCHOR)}",
        published_at=get_singapore_noon(report.sitting_date.date()),
        summary=_get_entry_summary(report),
    )


def _get_person_feed_xml(person: Person, site_origin: str, session: Session) -> str:
    membership_ids = [
        membership.id
        for membership in CRUDMembership(session).get_all_by_person_id(person.id)
    ]
    report_id_to_first_speech_ordinal = {
        report_id: first_speech_ordinal
        for report_id, first_speech_ordinal in CRUDSpeech(session)
        .get_report_id_to_first_speech_ordinal_by_membership_ids(membership_ids)
        .items()
        if report_id is not None
    }
    reports = _get_listed_reports(list(report_id_to_first_speech_ordinal), session)
    newest_sitting_date = (
        reports[0].sitting_date.date() if reports else _FIRST_SITTING_DATE_OF_ARCHIVE
    )
    return get_atom_feed_xml(
        feed_url=f"{site_origin}{get_person_feed_path(person.id)}",
        page_url=f"{site_origin}{get_person_path(person.id, get_person_slug(person.canonical_name))}",
        title=get_page_title(person.canonical_name),
        subtitle=_FEED_SUBTITLE,
        author_name=SITE_NAME,
        updated_at=get_singapore_noon(newest_sitting_date),
        entries=[
            _get_entry(
                report, report_id_to_first_speech_ordinal[report.id], site_origin
            )
            for report in reports
        ],
    )


def get_person_feed(person_id: int, session: Session) -> Optional[str]:
    if settings.site_url is None:
        raise PersonNotFoundException
    person = CRUDPerson(session).get(person_id)
    if person is None:
        return None
    return _get_person_feed_xml(
        person, settings.site_url.rstrip(URL_SEPARATOR), session
    )


def get_person_feed_path_of_old_id(old_person_id: int, session: Session) -> str:
    person_redirect = CRUDPersonRedirect(session).get(old_person_id)
    if person_redirect is None:
        raise PersonNotFoundException
    if CRUDPerson(session).get(person_redirect.person_id) is None:
        raise PersonNotFoundException
    return get_person_feed_path(person_redirect.person_id)
