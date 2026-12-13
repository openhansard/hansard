import re
from bisect import bisect_right
from dataclasses import dataclass
from datetime import date, datetime, time
from html import escape
from typing import Optional

from sqlmodel import Session

from crud.attendance import CRUDAttendance
from crud.attendance_office import CRUDAttendanceOffice
from crud.division import CRUDDivision
from crud.leave_period import CRUDLeavePeriod
from crud.leave_period_printing import CRUDLeavePeriodPrinting
from crud.legislative_assembly import CRUDLegislativeAssembly
from crud.membership import CRUDMembership
from crud.office_printed_range import CRUDOfficePrintedRange
from crud.party_affiliation import CRUDPartyAffiliation
from crud.report import CRUDReport
from crud.report_asker import CRUDReportAsker
from crud.sitting import CRUDSitting
from crud.speech import CRUDSpeech
from database.attendance import Attendance
from database.leave_period import LeavePeriod
from database.leave_period_printing import LeavePeriodPrinting
from database.legislative_assembly import LegislativeAssembly
from database.office_printed_range import OfficePrintedRange
from database.party_affiliation import PartyAffiliation
from database.person import Person
from database.report import Report
from database.sitting import Sitting
from database.speaker import Speaker
from enums import OfficeClass, ReportType
from exceptions.legislative_assembly import LegislativeAssemblyNotFoundException
from exceptions.sitting import SittingNotFoundException
from middleware.membership import get_membership_id_to_person
from middleware.takedown import get_taken_down_report_ids, is_report_slug_taken_down
from schemas.sitting import (
    AttendanceData,
    AttendanceLeaveNoteData,
    AttendanceOfficeData,
    GetAllOpeningSittingsResponse,
    GetAllSittingsResponse,
    GetSittingResponse,
    OpeningSittingData,
    OpeningSittingMemberData,
    OpeningSittingNominatedMemberData,
    SittingChamberTitleData,
    SittingData,
    SittingPersonData,
    SittingReportData,
    SittingReportPeopleData,
)
from settings import settings
from utils.atom_feed import AtomEntry, get_atom_feed_xml
from utils.legislative_assembly import get_legislative_assembly_election_year
from utils.oath import get_oaths, is_oath_of_attendance
from utils.page_address import get_sitting_path, get_sittings_feed_path
from utils.person_slug import get_person_slug
from utils.preview_tags import get_page_title
from utils.report_slug import get_report_slug
from utils.report_title import get_whitespace_collapsed_title
from utils.singapore_date import get_singapore_noon
from utils.site_address import SITE_NAME, URL_SEPARATOR
from utils.sitting_date import get_sitting_date_label, get_sitting_date_text
from utils.speaker_label import CHAIR_SPEAKER_LABEL_PATTERN
from validators.legislative_assembly import (
    get_validated_legislative_assembly_election_year,
)

_QUESTION_REPORT_TYPES = (
    ReportType.ORAL_ANSWER,
    ReportType.WRITTEN_ANSWER,
    ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION,
)
_FIRST_SPEAKER_REPORT_TYPES = (ReportType.BILL, ReportType.MOTION)
_LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER = 0
_FIRST_PARLIAMENT_NUMBER = 1
_FIRST_PARLIAMENT_FIRST_SITTING_DATE = date(1965, 12, 8)
_NOMINATED_MEMBER_LOCATION_NAME = "Nominated Member"
_CHAMBER_TITLE_COUNT = 8
_MAX_FEED_SITTINGS = 20
# NOTE: the first three titles and the count of the rest, as RowSitting in the app shows a sitting on the Sittings page
_FEED_PREVIEW_TITLE_COUNT = 3
_FIRST_SITTING_DATE_OF_ARCHIVE = date(1955, 4, 22)
_SITTINGS_PAGE_PATH = "/sittings"
_SITTINGS_FEED_TITLE = "Sittings"
_SITTINGS_FEED_SUBTITLE = "The newest 20 sittings, each listed once its record is on this site. Open Hansard is unofficial."
_SITTING_ENTRY_TITLE_PREFIX = "Sitting of "
_REPORT_NOUN = "report"
_REPORTS_NOUN = "reports"
_NO_FEED_SUMMARY = ""
_NO_MORE_COUNT_LINE = ""
_ADMINISTRATION_OF_OATHS_TITLE = "Administration of Oaths"
_WRITTEN_ANSWER_REPORT_TYPES = (
    ReportType.WRITTEN_ANSWER,
    ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION,
)
_WRITTEN_STATEMENT_REPORT_TYPES = (ReportType.WRITTEN_STATEMENT,)
_PREVIEW_LEFT_OUT_REPORT_TYPES = (
    ReportType.BILL_INTRODUCTION,
    ReportType.CLARIFICATION,
    ReportType.PERSONAL_EXPLANATION,
    ReportType.POINT_OF_ORDER,
)
_PROCEDURAL_TITLE_PATTERN = re.compile(
    r"order of business|rearrangement of (the )?business|exempted business"
    r"|^time limit for|adjournment to a later day|^adjournment( motion)?$"
    r"|adjournment of debate|suspension of standing order"
    r"|extension of (a )?sitting|^business motion|committee of selection"
    r"|proceedings on ministerial statement|dates? of second reading"
    r"|^sitting of parliament$",
    re.IGNORECASE,
)
_NON_CHAMBER_TITLE_REPORT_TYPES = (
    *_WRITTEN_ANSWER_REPORT_TYPES,
    *_WRITTEN_STATEMENT_REPORT_TYPES,
    ReportType.ADMIN_OATHS,
    ReportType.SPEAKER,
    ReportType.DEPUTY_SPEAKER,
    ReportType.ASSENT_TO_BILLS_PASSED,
)


def _get_validated_sitting(sitting_date: date, session: Session) -> Sitting:
    sitting = CRUDSitting(session).get_by_sitting_date(
        get_sitting_date_text(sitting_date)
    )
    if sitting is None:
        raise SittingNotFoundException
    return sitting


def _get_validated_reports(sitting_date: date, session: Session) -> list[Report]:
    reports = CRUDReport(session).get_all_by_sitting_date(
        datetime.combine(sitting_date, time.min)
    )
    if not reports:
        raise SittingNotFoundException
    return reports


def _get_leave_period_start_date(
    leave_period: LeavePeriod, first_printing_sitting_date: date
) -> date:
    if leave_period.start_date is None:
        return first_printing_sitting_date
    return leave_period.start_date


def _is_leave_period_covering_sitting_date(
    leave_period: LeavePeriod,
    first_printing_sitting_date: date,
    last_present_sitting_date: Optional[date],
    sitting_date: date,
) -> bool:
    start_date = _get_leave_period_start_date(leave_period, first_printing_sitting_date)
    if sitting_date < start_date:
        return False
    if leave_period.end_date is not None:
        return sitting_date <= leave_period.end_date
    # NOTE: no dates and no end wording means the reader could not read the entry (UNREAD), so the period covers no date
    if leave_period.start_date is None and leave_period.end_text is None:
        return False
    return last_present_sitting_date is None or last_present_sitting_date < start_date


def _get_leave_note_printing_sort_key(
    printing: LeavePeriodPrinting, sitting_date: date
) -> tuple[int, int, int]:
    if printing.sitting_date == sitting_date:
        return (0, 0, printing.ordinal)
    if printing.sitting_date < sitting_date:
        return (1, (sitting_date - printing.sitting_date).days, printing.ordinal)
    return (2, (printing.sitting_date - sitting_date).days, printing.ordinal)


def _get_membership_id_to_leave_note(
    sitting_date: date, absent_membership_ids: list[int], session: Session
) -> dict[int, AttendanceLeaveNoteData]:
    if CRUDLeavePeriodPrinting(session).get_count_by_sitting_date(sitting_date) == 0:
        return {}
    printings = CRUDLeavePeriodPrinting(session).get_all_by_membership_ids(
        absent_membership_ids
    )
    leave_period_id_to_leave_period = {
        leave_period.id: leave_period
        for leave_period in CRUDLeavePeriod(session).get_by_ids(
            sorted({printing.leave_period_id for printing in printings})
        )
    }
    leave_period_id_to_first_printing_sitting_date: dict[int, date] = {}
    for printing in sorted(printings, key=lambda printing: printing.sitting_date):
        leave_period_id_to_first_printing_sitting_date.setdefault(
            printing.leave_period_id, printing.sitting_date
        )
    membership_ids_with_open_ended_leave_period = sorted(
        {
            printing.speaker_id
            for printing in printings
            if printing.speaker_id is not None
            and leave_period_id_to_leave_period[printing.leave_period_id].end_date
            is None
        }
    )
    membership_id_to_last_present_sitting_date = CRUDAttendance(
        session
    ).get_membership_id_to_last_sitting_date_by_membership_ids_and_is_present_before_sitting_date(
        membership_ids_with_open_ended_leave_period, True, sitting_date
    )
    membership_id_to_leave_note: dict[int, AttendanceLeaveNoteData] = {}
    for printing in sorted(
        printings,
        key=lambda printing: _get_leave_note_printing_sort_key(printing, sitting_date),
    ):
        leave_period = leave_period_id_to_leave_period[printing.leave_period_id]
        if (
            printing.speaker_id is None
            or printing.speaker_id in membership_id_to_leave_note
            or not _is_leave_period_covering_sitting_date(
                leave_period,
                leave_period_id_to_first_printing_sitting_date[
                    printing.leave_period_id
                ],
                membership_id_to_last_present_sitting_date.get(printing.speaker_id),
                sitting_date,
            )
        ):
            continue
        membership_id_to_leave_note[printing.speaker_id] = AttendanceLeaveNoteData(
            printing_sitting_date=(
                None if printing.sitting_date == sitting_date else printing.sitting_date
            ),
            start_date=leave_period.start_date,
            end_date=leave_period.end_date,
            end_text=leave_period.end_text,
        )
    return membership_id_to_leave_note


def _get_attendance_id_to_offices(
    attendances: list[Attendance], sitting_date: date, session: Session
) -> dict[int, list[AttendanceOfficeData]]:
    attendance_id_to_membership_id = {
        attendance.id: attendance.speaker_id
        for attendance in attendances
        if attendance.speaker_id is not None
    }
    printed_ranges = CRUDOfficePrintedRange(
        session
    ).get_all_by_membership_ids_and_sitting_date_in_range(
        sorted(set(attendance_id_to_membership_id.values())), sitting_date
    )
    membership_id_and_office_printed_to_office_class = {
        (printed_range.speaker_id, printed_range.office_printed): (
            printed_range.office_class
        )
        for printed_range in printed_ranges
    }
    attendance_id_to_offices: dict[int, list[AttendanceOfficeData]] = {}
    for attendance_office in CRUDAttendanceOffice(session).get_all_by_attendance_ids(
        list(attendance_id_to_membership_id)
    ):
        membership_id = attendance_id_to_membership_id[attendance_office.attendance_id]
        attendance_id_to_offices.setdefault(attendance_office.attendance_id, []).append(
            AttendanceOfficeData(
                office_printed=attendance_office.office_printed,
                office_class=membership_id_and_office_printed_to_office_class[
                    (membership_id, attendance_office.office_printed)
                ],
            )
        )
    return attendance_id_to_offices


def _get_oath_reports(reports: list[Report], session: Session) -> list[Report]:
    oath_report_ids = [
        report.id
        for report in reports
        if report.title == _ADMINISTRATION_OF_OATHS_TITLE
        and not is_report_slug_taken_down(report.report_id)
    ]
    if not oath_report_ids:
        return []
    return CRUDReport(session).get_all_by_ids_with_markdown_content(oath_report_ids)


def _get_attendance_id_to_oath_place(
    attendances: list[Attendance], oath_reports: list[Report]
) -> dict[int, str]:
    attendance_id_to_oath_place: dict[int, str] = {}
    for oath_report in oath_reports:
        if oath_report.markdown_content is None:
            continue
        for oath in get_oaths(oath_report.markdown_content):
            matching_attendances = [
                attendance
                for attendance in attendances
                if is_oath_of_attendance(
                    oath, attendance.speaker_name or "", attendance.location_name or ""
                )
            ]
            if len(matching_attendances) == 1:
                attendance_id_to_oath_place.setdefault(
                    matching_attendances[0].id, oath.place
                )
    return attendance_id_to_oath_place


def _get_attendance_data(
    attendance: Attendance,
    membership_id_to_person: dict[int, Person],
    membership_id_to_leave_note: dict[int, AttendanceLeaveNoteData],
    attendance_id_to_offices: dict[int, list[AttendanceOfficeData]],
    attendance_id_to_oath_place: dict[int, str],
) -> AttendanceData:
    person = (
        membership_id_to_person.get(attendance.speaker_id)
        if attendance.speaker_id is not None
        else None
    )
    leave_note = (
        membership_id_to_leave_note.get(attendance.speaker_id)
        if attendance.speaker_id is not None
        else None
    )
    if person is None:
        return AttendanceData(
            name=attendance.speaker_name or "",
            is_present=bool(attendance.is_present),
            constituency=attendance.location_name or "",
            person_id=None,
            person_slug="",
            person_name="",
            leave_note=leave_note,
            offices=attendance_id_to_offices.get(attendance.id, []),
            oath_place=attendance_id_to_oath_place.get(attendance.id),
        )
    return AttendanceData(
        name=attendance.speaker_name or "",
        is_present=bool(attendance.is_present),
        constituency=attendance.location_name or "",
        person_id=person.id,
        person_slug=get_person_slug(person.canonical_name),
        person_name=person.canonical_name,
        leave_note=leave_note,
        offices=attendance_id_to_offices.get(attendance.id, []),
        oath_place=attendance_id_to_oath_place.get(attendance.id),
    )


def _get_attendance_sort_key(attendance: AttendanceData) -> tuple[bool, str]:
    return (
        not attendance.is_present,
        (attendance.person_name or attendance.name).casefold(),
    )


def _get_neighbour_sitting_date(
    neighbour_datetime: Optional[datetime],
) -> Optional[date]:
    if neighbour_datetime is None:
        return None
    return neighbour_datetime.date()


def get_sitting(sitting_date: date, session: Session) -> GetSittingResponse:
    sitting = _get_validated_sitting(sitting_date, session)
    sitting_datetime = datetime.combine(sitting_date, time.min)
    reports = _get_validated_reports(sitting_date, session)
    report_ids_with_text = set(
        CRUDReport(session).get_all_ids_with_text_by_ids(
            [report.id for report in reports]
        )
    )
    sprs_report_id_to_division_count = CRUDDivision(
        session
    ).get_sprs_report_id_to_count_by_sprs_report_ids(
        [report.report_id for report in reports]
    )
    attendances = CRUDAttendance(session).get_all_by_sitting_id(sitting.id)
    membership_ids = sorted(
        {
            attendance.speaker_id
            for attendance in attendances
            if attendance.speaker_id is not None
        }
    )
    membership_id_to_person = get_membership_id_to_person(membership_ids, session)
    membership_id_to_leave_note = (
        _get_membership_id_to_leave_note(
            sitting_date,
            sorted(
                {
                    attendance.speaker_id
                    for attendance in attendances
                    if attendance.speaker_id is not None and not attendance.is_present
                }
            ),
            session,
        )
        if settings.is_leave_endpoints_enabled
        else {}
    )
    attendance_id_to_offices = _get_attendance_id_to_offices(
        attendances, sitting_date, session
    )
    attendance_id_to_oath_place = _get_attendance_id_to_oath_place(
        attendances, _get_oath_reports(reports, session)
    )
    sitting_numbers = [
        report.sitting_number for report in reports if report.sitting_number is not None
    ]
    return GetSittingResponse(
        sitting_date=sitting_date,
        parliament_number=reports[0].parliament_number,
        volume_number=reports[0].volume_number,
        sitting_number=max(sitting_numbers, default=None),
        session_number=sitting.session_no,
        previous_sitting_date=_get_neighbour_sitting_date(
            CRUDReport(session).get_previous_sitting_date(sitting_datetime)
        ),
        next_sitting_date=_get_neighbour_sitting_date(
            CRUDReport(session).get_next_sitting_date(sitting_datetime)
        ),
        reports=[
            SittingReportData(
                report_slug=get_report_slug(report.report_id),
                title=report.title,
                subtitle=report.subtitle or "",
                report_type=report.report_type,
                speech_number=report.speech_number,
                is_text_available=report.id in report_ids_with_text,
                division_count=sprs_report_id_to_division_count.get(
                    report.report_id, 0
                ),
            )
            for report in reports
            if not is_report_slug_taken_down(report.report_id)
        ],
        is_attendance_available=len(attendances) > 0,
        attendance=sorted(
            (
                _get_attendance_data(
                    attendance,
                    membership_id_to_person,
                    membership_id_to_leave_note,
                    attendance_id_to_offices,
                    attendance_id_to_oath_place,
                )
                for attendance in attendances
            ),
            key=_get_attendance_sort_key,
        ),
    )


def _get_sitting_person_data(person: Person) -> SittingPersonData:
    return SittingPersonData(
        person_id=person.id,
        person_slug=get_person_slug(person.canonical_name),
        person_name=person.canonical_name,
    )


def _get_matched_person(
    speaker_id: Optional[int], membership_id_to_person: dict[int, Person]
) -> Optional[Person]:
    if speaker_id is None:
        return None
    return membership_id_to_person.get(speaker_id)


# NOTE: the React sitting page shows each report's type but not its MP, so this serves the server text alone; an asker with no matched person drops out, as on the report page, and a Bill or motion whose first speaker outside the chair is not matched to a person has none, never the next speaker who is
def get_sitting_report_people(
    sitting_date: date, session: Session
) -> dict[str, SittingReportPeopleData]:
    reports = [
        report
        for report in CRUDReport(session).get_all_by_sitting_date(
            datetime.combine(sitting_date, time.min)
        )
        if not is_report_slug_taken_down(report.report_id)
    ]
    askers = CRUDReportAsker(session).get_all_by_report_ids(
        [
            report.id
            for report in reports
            if report.report_type in _QUESTION_REPORT_TYPES
        ]
    )
    first_speeches = CRUDSpeech(
        session
    ).get_all_first_by_report_ids_excluding_speaker_pattern(
        [
            report.id
            for report in reports
            if report.report_type in _FIRST_SPEAKER_REPORT_TYPES
        ],
        CHAIR_SPEAKER_LABEL_PATTERN,
    )
    membership_ids = sorted(
        {asker.speaker_id for asker in askers if asker.speaker_id is not None}
        | {
            speech.speaker_id
            for speech in first_speeches
            if speech.speaker_id is not None
        }
    )
    membership_id_to_person = get_membership_id_to_person(membership_ids, session)
    report_id_to_askers: dict[int, list[SittingPersonData]] = {}
    for asker in askers:
        matched_person = _get_matched_person(asker.speaker_id, membership_id_to_person)
        if matched_person is not None:
            report_id_to_askers.setdefault(asker.report_id, []).append(
                _get_sitting_person_data(matched_person)
            )
    report_id_to_first_speaker: dict[int, SittingPersonData] = {}
    for speech in first_speeches:
        matched_person = _get_matched_person(speech.speaker_id, membership_id_to_person)
        if matched_person is not None and speech.report_id is not None:
            report_id_to_first_speaker[speech.report_id] = _get_sitting_person_data(
                matched_person
            )
    return {
        get_report_slug(report.report_id): SittingReportPeopleData(
            askers=report_id_to_askers.get(report.id, []),
            first_speaker=report_id_to_first_speaker.get(report.id),
        )
        for report in reports
    }


def _is_preview_report(report: Report) -> bool:
    return (
        report.report_type not in _PREVIEW_LEFT_OUT_REPORT_TYPES
        and _PROCEDURAL_TITLE_PATTERN.search(report.title) is None
    )


def _get_reports_without_repeated_titles(reports: list[Report]) -> list[Report]:
    seen_titles: set[str] = set()
    kept_reports: list[Report] = []
    for report in reports:
        lowercase_title = report.title.strip().lower()
        if lowercase_title not in seen_titles:
            seen_titles.add(lowercase_title)
            kept_reports.append(report)
    return kept_reports


def _get_reports_with_one_of_each_type_first(reports: list[Report]) -> list[Report]:
    report_type_to_seen_count: dict[str, int] = {}
    earlier_same_type_counts: list[int] = []
    for report in reports:
        seen_count = report_type_to_seen_count.get(report.report_type, 0)
        earlier_same_type_counts.append(seen_count)
        report_type_to_seen_count[report.report_type] = seen_count + 1
    positions = sorted(
        range(len(reports)),
        key=lambda position: (earlier_same_type_counts[position], position),
    )
    return [reports[position] for position in positions]


def _get_preview_reports(chamber_reports: list[Report]) -> list[Report]:
    preview_reports = _get_reports_without_repeated_titles(
        [report for report in chamber_reports if _is_preview_report(report)]
    )
    if not preview_reports:
        return _get_reports_without_repeated_titles(chamber_reports)
    return preview_reports


def _get_chamber_title_reports(chamber_reports: list[Report]) -> list[Report]:
    return _get_reports_with_one_of_each_type_first(
        _get_preview_reports(chamber_reports)
    )[:_CHAMBER_TITLE_COUNT]


def _get_validated_legislative_assembly(
    election_year: int, session: Session
) -> LegislativeAssembly:
    legislative_assembly = CRUDLegislativeAssembly(session).get(election_year)
    if legislative_assembly is None:
        raise LegislativeAssemblyNotFoundException
    return legislative_assembly


def _get_sitting_date_to_volume_number(
    parliament_number: Optional[int],
    year: Optional[int],
    assembly_election_year: Optional[int],
    session: Session,
) -> dict[datetime, int]:
    if assembly_election_year is None:
        return CRUDReport(
            session
        ).get_sitting_date_to_volume_number_by_parliament_number_and_year_and_sitting_date_from_and_sitting_date_to(
            parliament_number, year, None, None
        )
    legislative_assembly = _get_validated_legislative_assembly(
        assembly_election_year, session
    )
    return CRUDReport(
        session
    ).get_sitting_date_to_volume_number_by_parliament_number_and_year_and_sitting_date_from_and_sitting_date_to(
        parliament_number,
        year,
        legislative_assembly.first_sitting_date,
        legislative_assembly.last_sitting_date,
    )


def _get_sitting_legislative_assembly_election_year(
    sitting_date: date,
    parliament_number: int,
    election_year_to_first_sitting_date: dict[int, date],
    election_year_to_last_sitting_date: dict[int, date],
) -> Optional[int]:
    if parliament_number != _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER:
        return None
    return get_validated_legislative_assembly_election_year(
        get_legislative_assembly_election_year(
            sitting_date,
            election_year_to_first_sitting_date,
            election_year_to_last_sitting_date,
        )
    )


def get_all_sittings(
    parliament_number: Optional[int],
    year: Optional[int],
    assembly_election_year: Optional[int],
    session: Session,
) -> GetAllSittingsResponse:
    taken_down_report_ids = get_taken_down_report_ids(session)
    sitting_date_to_volume_number = _get_sitting_date_to_volume_number(
        parliament_number, year, assembly_election_year, session
    )
    legislative_assemblies = CRUDLegislativeAssembly(session).get_all()
    election_year_to_first_sitting_date = {
        legislative_assembly.election_year: legislative_assembly.first_sitting_date
        for legislative_assembly in legislative_assemblies
    }
    election_year_to_last_sitting_date = {
        legislative_assembly.election_year: legislative_assembly.last_sitting_date
        for legislative_assembly in legislative_assemblies
    }
    sitting_dates = list(sitting_date_to_volume_number)
    sitting_date_to_parliament_number = CRUDReport(
        session
    ).get_sitting_date_to_parliament_number_by_sitting_dates(sitting_dates)
    sitting_date_to_sitting_number = CRUDReport(
        session
    ).get_sitting_date_to_sitting_number_by_sitting_dates(sitting_dates)
    sitting_date_to_report_count = CRUDReport(
        session
    ).get_sitting_date_to_report_count_by_sitting_dates_excluding_ids(
        sitting_dates, taken_down_report_ids
    )
    sitting_date_to_written_answer_count = CRUDReport(
        session
    ).get_sitting_date_to_report_count_by_sitting_dates_and_report_types_excluding_ids(
        sitting_dates, _WRITTEN_ANSWER_REPORT_TYPES, taken_down_report_ids
    )
    sitting_date_to_written_statement_count = CRUDReport(
        session
    ).get_sitting_date_to_report_count_by_sitting_dates_and_report_types_excluding_ids(
        sitting_dates, _WRITTEN_STATEMENT_REPORT_TYPES, taken_down_report_ids
    )
    chamber_reports = CRUDReport(
        session
    ).get_all_by_sitting_dates_excluding_report_types_and_ids(
        sitting_dates, _NON_CHAMBER_TITLE_REPORT_TYPES, taken_down_report_ids
    )
    sitting_date_to_chamber_reports: dict[datetime, list[Report]] = {}
    for report in chamber_reports:
        sitting_date_to_chamber_reports.setdefault(report.sitting_date, []).append(
            report
        )
    sitting_date_to_chamber_titles = {
        sitting_date: [
            SittingChamberTitleData(
                report_slug=get_report_slug(report.report_id), title=report.title
            )
            for report in _get_chamber_title_reports(sitting_chamber_reports)
        ]
        for sitting_date, sitting_chamber_reports in (
            sitting_date_to_chamber_reports.items()
        )
    }
    sitting_date_text_to_session_number = CRUDSitting(
        session
    ).get_sitting_date_to_session_number_by_sitting_dates(
        [get_sitting_date_text(sitting_date.date()) for sitting_date in sitting_dates]
    )
    sittings = [
        SittingData(
            sitting_date=sitting_date.date(),
            parliament_number=sitting_date_to_parliament_number[sitting_date],
            legislative_assembly_election_year=_get_sitting_legislative_assembly_election_year(
                sitting_date.date(),
                sitting_date_to_parliament_number[sitting_date],
                election_year_to_first_sitting_date,
                election_year_to_last_sitting_date,
            ),
            volume_number=volume_number,
            sitting_number=sitting_date_to_sitting_number[sitting_date],
            session_number=sitting_date_text_to_session_number.get(
                get_sitting_date_text(sitting_date.date())
            ),
            report_count=sitting_date_to_report_count[sitting_date],
            written_answer_count=sitting_date_to_written_answer_count.get(
                sitting_date, 0
            ),
            written_statement_count=sitting_date_to_written_statement_count.get(
                sitting_date, 0
            ),
            chamber_titles=sitting_date_to_chamber_titles.get(sitting_date, []),
        )
        for sitting_date, volume_number in sitting_date_to_volume_number.items()
    ]
    return GetAllSittingsResponse(sittings=sittings)


@dataclass(frozen=True)
class _Opening:
    sitting_date: date
    parliament_number: int
    legislative_assembly_election_year: Optional[int]
    next_sitting_date: Optional[date]


def _get_next_sitting_date(
    sitting_dates: list[date], sitting_date: date
) -> Optional[date]:
    later_sitting_date_index = bisect_right(sitting_dates, sitting_date)
    if later_sitting_date_index == len(sitting_dates):
        return None
    return sitting_dates[later_sitting_date_index]


def _get_openings(session: Session) -> list[_Opening]:
    sitting_dates = sorted(
        sitting_datetime.date()
        for sitting_datetime in CRUDReport(session).get_all_sitting_dates()
    )
    legislative_assembly_openings = [
        _Opening(
            sitting_date=legislative_assembly.first_sitting_date,
            parliament_number=_LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
            legislative_assembly_election_year=legislative_assembly.election_year,
            next_sitting_date=_get_next_sitting_date(
                sitting_dates, legislative_assembly.first_sitting_date
            ),
        )
        for legislative_assembly in CRUDLegislativeAssembly(session).get_all()
    ]
    parliament_openings = [
        _Opening(
            sitting_date=first_sitting_datetime.date(),
            parliament_number=parliament_number,
            legislative_assembly_election_year=None,
            next_sitting_date=_get_next_sitting_date(
                sitting_dates, first_sitting_datetime.date()
            ),
        )
        for parliament_number, first_sitting_datetime in sorted(
            CRUDReport(session).get_parliament_number_to_first_sitting_date().items()
        )
        if parliament_number != _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    ]
    return [*legislative_assembly_openings, *parliament_openings]


def _get_office_class_on_sitting_date(
    printed_ranges: list[OfficePrintedRange], sitting_datetime: datetime
) -> OfficeClass:
    return [
        printed_range.office_class
        for printed_range in printed_ranges
        if printed_range.first_sitting_date <= sitting_datetime
        and printed_range.last_sitting_date >= sitting_datetime
    ][-1]


def _get_opening_attendance_id_to_offices(
    attendances: list[Attendance],
    sitting_id_to_sitting_date: dict[int, date],
    session: Session,
) -> dict[int, list[AttendanceOfficeData]]:
    attendance_id_to_membership_id = {
        attendance.id: attendance.speaker_id
        for attendance in attendances
        if attendance.speaker_id is not None
    }
    attendance_id_to_sitting_datetime = {
        attendance.id: datetime.combine(
            sitting_id_to_sitting_date[attendance.sitting_id], time.min
        )
        for attendance in attendances
        if attendance.sitting_id is not None
    }
    membership_id_and_office_printed_to_printed_ranges: dict[
        tuple[int, str], list[OfficePrintedRange]
    ] = {}
    for printed_range in CRUDOfficePrintedRange(session).get_all_by_membership_ids(
        sorted(set(attendance_id_to_membership_id.values()))
    ):
        membership_id_and_office_printed_to_printed_ranges.setdefault(
            (printed_range.speaker_id, printed_range.office_printed), []
        ).append(printed_range)
    attendance_id_to_offices: dict[int, list[AttendanceOfficeData]] = {}
    for attendance_office in CRUDAttendanceOffice(session).get_all_by_attendance_ids(
        list(attendance_id_to_membership_id)
    ):
        attendance_id_to_offices.setdefault(attendance_office.attendance_id, []).append(
            AttendanceOfficeData(
                office_printed=attendance_office.office_printed,
                office_class=_get_office_class_on_sitting_date(
                    membership_id_and_office_printed_to_printed_ranges[
                        (
                            attendance_id_to_membership_id[
                                attendance_office.attendance_id
                            ],
                            attendance_office.office_printed,
                        )
                    ],
                    attendance_id_to_sitting_datetime[attendance_office.attendance_id],
                ),
            )
        )
    return attendance_id_to_offices


def _get_party_affiliation_sort_key(
    party_affiliation: PartyAffiliation,
) -> tuple[date, int]:
    return (party_affiliation.started_on, party_affiliation.id)


def _get_term_party_affiliations(
    party_affiliations: list[PartyAffiliation],
    opening: _Opening,
    is_legislative_assembly_member: bool,
) -> list[PartyAffiliation]:
    if opening.parliament_number != _FIRST_PARLIAMENT_NUMBER:
        return party_affiliations
    if not is_legislative_assembly_member:
        return party_affiliations
    # NOTE: a member of the 1st Parliament who sat in the Legislative Assembly kept the one membership, so an affiliation dated before the 1st Parliament's opening is an Assembly term's, as the People page files it
    return [
        party_affiliation
        for party_affiliation in party_affiliations
        if party_affiliation.started_on >= opening.sitting_date
    ]


def _get_party_on_opening_date(
    membership: Speaker, party_affiliations: list[PartyAffiliation], opening_date: date
) -> str:
    if not membership.is_member:
        return ""
    started_party_affiliations = [
        party_affiliation
        for party_affiliation in party_affiliations
        if party_affiliation.started_on <= opening_date
    ]
    if not started_party_affiliations:
        return membership.party
    return max(started_party_affiliations, key=_get_party_affiliation_sort_key).party


def _get_opening_sitting_member_data(
    attendance: Attendance,
    person: Optional[Person],
    party: str,
    attendance_id_to_offices: dict[int, list[AttendanceOfficeData]],
) -> OpeningSittingMemberData:
    if person is None:
        return OpeningSittingMemberData(
            name=attendance.speaker_name or "",
            constituency=attendance.location_name or "",
            person_id=None,
            person_slug="",
            person_name="",
            party="",
            offices=attendance_id_to_offices.get(attendance.id, []),
        )
    return OpeningSittingMemberData(
        name=attendance.speaker_name or "",
        constituency=attendance.location_name or "",
        person_id=person.id,
        person_slug=get_person_slug(person.canonical_name),
        person_name=person.canonical_name,
        party=party,
        offices=attendance_id_to_offices.get(attendance.id, []),
    )


def _get_listed_attendance_sort_key(
    attendance: Attendance, person: Optional[Person]
) -> tuple[bool, str]:
    if person is None:
        return (not attendance.is_present, (attendance.speaker_name or "").casefold())
    return (not attendance.is_present, person.canonical_name.casefold())


def _get_attendance_person(
    attendance: Attendance, membership_id_to_person: dict[int, Person]
) -> Optional[Person]:
    if attendance.speaker_id is None:
        return None
    return membership_id_to_person.get(attendance.speaker_id)


def _get_attendance_party(
    attendance: Attendance,
    opening: _Opening,
    membership_id_to_membership: dict[int, Speaker],
    membership_id_to_party_affiliations: dict[int, list[PartyAffiliation]],
    legislative_assembly_member_ids: set[int],
) -> str:
    if attendance.speaker_id is None:
        return ""
    return _get_party_on_opening_date(
        membership_id_to_membership[attendance.speaker_id],
        _get_term_party_affiliations(
            membership_id_to_party_affiliations.get(attendance.speaker_id, []),
            opening,
            attendance.speaker_id in legislative_assembly_member_ids,
        ),
        opening.sitting_date,
    )


def _get_next_sitting_attendances(
    opening: _Opening, sitting_date_to_attendances: dict[date, list[Attendance]]
) -> list[Attendance]:
    if opening.next_sitting_date is None:
        return []
    return sitting_date_to_attendances.get(opening.next_sitting_date, [])


def _get_opening_sitting_member_datas(
    opening: _Opening,
    sitting_date_to_attendances: dict[date, list[Attendance]],
    membership_id_to_person: dict[int, Person],
    membership_id_to_membership: dict[int, Speaker],
    membership_id_to_party_affiliations: dict[int, list[PartyAffiliation]],
    legislative_assembly_member_ids: set[int],
    attendance_id_to_offices: dict[int, list[AttendanceOfficeData]],
) -> list[OpeningSittingMemberData]:
    opening_attendances = sitting_date_to_attendances.get(opening.sitting_date, [])
    opening_person_ids = {
        membership_id_to_person[attendance.speaker_id].id
        for attendance in opening_attendances
        if attendance.speaker_id is not None
        and attendance.speaker_id in membership_id_to_person
    }
    # NOTE: the next sitting's list adds any member the opening list leaves out, so every member of the House is seated
    added_attendances = [
        attendance
        for attendance in _get_next_sitting_attendances(
            opening, sitting_date_to_attendances
        )
        if attendance.speaker_id is not None
        and attendance.speaker_id in membership_id_to_person
        and membership_id_to_person[attendance.speaker_id].id not in opening_person_ids
    ]
    return [
        _get_opening_sitting_member_data(
            attendance,
            _get_attendance_person(attendance, membership_id_to_person),
            _get_attendance_party(
                attendance,
                opening,
                membership_id_to_membership,
                membership_id_to_party_affiliations,
                legislative_assembly_member_ids,
            ),
            attendance_id_to_offices,
        )
        for listed_attendances in (opening_attendances, added_attendances)
        for attendance in sorted(
            listed_attendances,
            key=lambda attendance: _get_listed_attendance_sort_key(
                attendance, _get_attendance_person(attendance, membership_id_to_person)
            ),
        )
    ]


def _get_opening_sitting_nominated_member_datas(
    opening: _Opening,
    nominated_membership_ids: list[int],
    membership_id_to_person: dict[int, Person],
    membership_id_to_membership: dict[int, Speaker],
    membership_id_to_location_names: dict[int, list[str]],
    membership_id_to_first_sitting_date: dict[int, date],
) -> list[OpeningSittingNominatedMemberData]:
    if opening.legislative_assembly_election_year is not None:
        return []
    return sorted(
        (
            OpeningSittingNominatedMemberData(
                person_id=membership_id_to_person[membership_id].id,
                person_slug=get_person_slug(
                    membership_id_to_person[membership_id].canonical_name
                ),
                person_name=membership_id_to_person[membership_id].canonical_name,
                first_sitting_date=membership_id_to_first_sitting_date[membership_id],
            )
            for membership_id in nominated_membership_ids
            if membership_id in membership_id_to_person
            and membership_id_to_membership[membership_id].parliament_number
            == opening.parliament_number
            and membership_id_to_membership[membership_id].is_member
            and _NOMINATED_MEMBER_LOCATION_NAME
            in membership_id_to_location_names.get(membership_id, [])
            and membership_id in membership_id_to_first_sitting_date
        ),
        key=lambda nominated_member: nominated_member.person_name.casefold(),
    )


def get_all_opening_sittings(session: Session) -> GetAllOpeningSittingsResponse:
    openings = _get_openings(session)
    listed_sitting_dates = sorted(
        {opening.sitting_date for opening in openings}
        | {
            opening.next_sitting_date
            for opening in openings
            if opening.next_sitting_date is not None
        }
    )
    sitting_date_text_to_sitting_date = {
        get_sitting_date_text(sitting_date): sitting_date
        for sitting_date in listed_sitting_dates
    }
    sitting_id_to_sitting_date = {
        sitting.id: sitting_date_text_to_sitting_date[sitting.sitting_date]
        for sitting in CRUDSitting(session).get_all_by_sitting_dates(
            list(sitting_date_text_to_sitting_date)
        )
        if sitting.sitting_date is not None
    }
    attendances = CRUDAttendance(session).get_all_by_sitting_ids(
        list(sitting_id_to_sitting_date)
    )
    sitting_date_to_attendances: dict[date, list[Attendance]] = {}
    for attendance in attendances:
        if attendance.sitting_id is None:
            continue
        sitting_date_to_attendances.setdefault(
            sitting_id_to_sitting_date[attendance.sitting_id], []
        ).append(attendance)
    listed_membership_ids = sorted(
        {
            attendance.speaker_id
            for attendance in attendances
            if attendance.speaker_id is not None
        }
    )
    nominated_membership_ids = CRUDAttendance(
        session
    ).get_all_membership_ids_by_location_name(_NOMINATED_MEMBER_LOCATION_NAME)
    membership_ids = sorted({*listed_membership_ids, *nominated_membership_ids})
    membership_id_to_person = get_membership_id_to_person(membership_ids, session)
    membership_id_to_membership = {
        membership.id: membership
        for membership in CRUDMembership(session).get_by_ids(membership_ids)
    }
    membership_id_to_party_affiliations: dict[int, list[PartyAffiliation]] = {}
    for party_affiliation in CRUDPartyAffiliation(session).get_all_by_membership_ids(
        listed_membership_ids
    ):
        membership_id_to_party_affiliations.setdefault(
            party_affiliation.speaker_id, []
        ).append(party_affiliation)
    legislative_assembly_member_ids = set(
        CRUDAttendance(
            session
        ).get_all_membership_ids_by_membership_ids_and_sitting_date_before(
            [
                membership_id
                for membership_id in listed_membership_ids
                if membership_id_to_membership[membership_id].parliament_number
                == _FIRST_PARLIAMENT_NUMBER
            ],
            _FIRST_PARLIAMENT_FIRST_SITTING_DATE,
        )
    )
    attendance_id_to_offices = _get_opening_attendance_id_to_offices(
        attendances, sitting_id_to_sitting_date, session
    )
    membership_id_to_location_names = CRUDAttendance(
        session
    ).get_membership_id_to_location_names_by_membership_ids_in_own_parliament(
        nominated_membership_ids
    )
    membership_id_to_first_sitting_date = CRUDAttendance(
        session
    ).get_membership_id_to_first_sitting_date_by_membership_ids_in_own_parliament(
        nominated_membership_ids
    )
    return GetAllOpeningSittingsResponse(
        opening_sittings=[
            OpeningSittingData(
                sitting_date=opening.sitting_date,
                parliament_number=opening.parliament_number,
                legislative_assembly_election_year=opening.legislative_assembly_election_year,
                members=_get_opening_sitting_member_datas(
                    opening,
                    sitting_date_to_attendances,
                    membership_id_to_person,
                    membership_id_to_membership,
                    membership_id_to_party_affiliations,
                    legislative_assembly_member_ids,
                    attendance_id_to_offices,
                ),
                nominated_members=_get_opening_sitting_nominated_member_datas(
                    opening,
                    nominated_membership_ids,
                    membership_id_to_person,
                    membership_id_to_membership,
                    membership_id_to_location_names,
                    membership_id_to_first_sitting_date,
                ),
            )
            for opening in openings
        ]
    )


def _get_newest_sittings(session: Session) -> list[SittingData]:
    newest_sitting_date = CRUDReport(session).get_max_sitting_date()
    oldest_sitting_date = CRUDReport(session).get_min_sitting_date()
    if newest_sitting_date is None or oldest_sitting_date is None:
        return []
    sittings: list[SittingData] = []
    for year in range(newest_sitting_date.year, oldest_sitting_date.year - 1, -1):
        sittings.extend(reversed(get_all_sittings(None, year, None, session).sittings))
        if len(sittings) >= _MAX_FEED_SITTINGS:
            break
    return sittings[:_MAX_FEED_SITTINGS]


def _get_report_count_summary_html(report_count: int) -> str:
    if report_count == 0:
        return _NO_FEED_SUMMARY
    noun = _REPORT_NOUN if report_count == 1 else _REPORTS_NOUN
    return f"<p>{report_count:,} {noun}</p>"


def _get_more_count_html(more_count: int) -> str:
    if more_count <= 0:
        return _NO_MORE_COUNT_LINE
    return f"<p>and {more_count:,} more</p>"


def _get_sitting_entry_summary_html(sitting: SittingData) -> str:
    preview_titles = sitting.chamber_titles[:_FEED_PREVIEW_TITLE_COUNT]
    if not preview_titles:
        return _get_report_count_summary_html(sitting.report_count)
    title_items_html = "".join(
        f"<li>{escape(get_whitespace_collapsed_title(chamber_title.title))}</li>"
        for chamber_title in preview_titles
    )
    more_count_html = _get_more_count_html(sitting.report_count - len(preview_titles))
    return f"<ul>{title_items_html}</ul>{more_count_html}"


def _get_sitting_entry(sitting: SittingData, site_origin: str) -> AtomEntry:
    sitting_url = f"{site_origin}{get_sitting_path(sitting.sitting_date)}"
    return AtomEntry(
        url=sitting_url,
        title=f"{_SITTING_ENTRY_TITLE_PREFIX}{get_sitting_date_label(sitting.sitting_date)}",
        link_url=sitting_url,
        published_at=get_singapore_noon(sitting.sitting_date),
        summary=_get_sitting_entry_summary_html(sitting),
        is_summary_html=True,
    )


def get_sittings_feed(session: Session) -> str:
    if settings.site_url is None:
        raise SittingNotFoundException
    site_origin = settings.site_url.rstrip(URL_SEPARATOR)
    sittings = _get_newest_sittings(session)
    newest_sitting_date = (
        sittings[0].sitting_date if sittings else _FIRST_SITTING_DATE_OF_ARCHIVE
    )
    return get_atom_feed_xml(
        feed_url=f"{site_origin}{get_sittings_feed_path()}",
        page_url=f"{site_origin}{_SITTINGS_PAGE_PATH}",
        title=get_page_title(_SITTINGS_FEED_TITLE),
        subtitle=_SITTINGS_FEED_SUBTITLE,
        author_name=SITE_NAME,
        updated_at=get_singapore_noon(newest_sitting_date),
        entries=[_get_sitting_entry(sitting, site_origin) for sitting in sittings],
    )
