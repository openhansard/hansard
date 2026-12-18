from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional

from sqlmodel import Session

from crud.attendance import CRUDAttendance
from crud.division import CRUDDivision
from crud.legislative_assembly import CRUDLegislativeAssembly
from crud.membership import CRUDMembership
from crud.party_affiliation import CRUDPartyAffiliation
from crud.person import CRUDPerson
from crud.person_name_spelling import CRUDPersonNameSpelling
from crud.person_redirect import CRUDPersonRedirect
from crud.report import CRUDReport
from crud.report_asker import CRUDReportAsker
from crud.speech import CRUDSpeech
from database.attendance import Attendance
from database.legislative_assembly import LegislativeAssembly
from database.party_affiliation import PartyAffiliation
from database.person import Person
from database.report import Report
from database.speaker import Speaker
from enums import PersonReportFilter, ReportType
from exceptions.person import PersonNotFoundException, PersonPartyNotFoundException
from exceptions.search import SearchConstituencyNotFoundException
from middleware.takedown import get_taken_down_report_ids, is_report_slug_taken_down
from schemas.person import (
    GetAllPersonsResponse,
    GetPersonReportsResponse,
    GetPersonResponse,
    MembershipData,
    ParliamentCountData,
    PartyAffiliationData,
    PartyAffiliationSourceReportData,
    PersonData,
    PersonMembershipData,
    PersonNameSpellingData,
    PersonReportData,
    ReportTypeCountData,
)
from utils.legislative_assembly import get_legislative_assembly_election_year
from utils.person_slug import get_person_slug
from utils.report_slug import get_report_slug
from utils.site_address import PERSON_PATH_PREFIX
from validators.legislative_assembly import (
    get_validated_legislative_assembly_election_year,
)

_LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER = 0
_FIRST_PARLIAMENT_NUMBER = 1
_FIRST_PARLIAMENT_FIRST_SITTING_DATE = date(1965, 12, 8)
_NAME_SUFFIX_SEPARATOR = ","

# NOTE: replaced whole and never mutated, so a request thread never reads a half-written answer
_cached_all_persons: Optional[GetAllPersonsResponse] = None


def _get_validated_person(person_id: int, session: Session) -> Person:
    person = CRUDPerson(session).get(person_id)
    if person is None:
        raise PersonNotFoundException
    return person


def _get_person_sort_key(person: Person) -> tuple[str, int]:
    return (person.canonical_name.casefold(), person.id)


def _get_source_report_data(
    source_report_id: Optional[int], report_id_to_report: dict[int, Report]
) -> Optional[PartyAffiliationSourceReportData]:
    if source_report_id is None:
        return None
    if source_report_id not in report_id_to_report:
        return None
    source_report = report_id_to_report[source_report_id]
    return PartyAffiliationSourceReportData(
        report_slug=get_report_slug(source_report.report_id),
        sitting_date=source_report.sitting_date.date(),
    )


def _get_membership_id_to_party_affiliations(
    party_affiliations: list[PartyAffiliation], session: Session
) -> dict[int, list[PartyAffiliationData]]:
    source_report_ids = [
        party_affiliation.source_report_id
        for party_affiliation in party_affiliations
        if party_affiliation.source_report_id is not None
    ]
    report_id_to_report = {
        report.id: report
        for report in CRUDReport(session).get_by_ids(source_report_ids)
        if not is_report_slug_taken_down(report.report_id)
    }
    membership_id_to_party_affiliations: dict[int, list[PartyAffiliationData]] = {}
    for party_affiliation in party_affiliations:
        membership_id_to_party_affiliations.setdefault(
            party_affiliation.speaker_id, []
        ).append(
            PartyAffiliationData(
                party=party_affiliation.party,
                started_on=party_affiliation.started_on,
                started_on_precision=party_affiliation.started_on_precision,
                is_started_on_upper_bound=party_affiliation.is_started_on_upper_bound,
                event=party_affiliation.event,
                source_url=party_affiliation.source_url,
                source_report=_get_source_report_data(
                    party_affiliation.source_report_id, report_id_to_report
                ),
            )
        )
    return membership_id_to_party_affiliations


def _get_person_id_to_name_spellings(
    person_ids: list[int], session: Session
) -> dict[int, list[PersonNameSpellingData]]:
    person_id_to_name_spellings: dict[int, list[PersonNameSpellingData]] = {}
    for person_name_spelling in CRUDPersonNameSpelling(session).get_all_by_person_ids(
        person_ids
    ):
        person_id_to_name_spellings.setdefault(
            person_name_spelling.person_id, []
        ).append(
            PersonNameSpellingData(
                spelling=person_name_spelling.spelling,
                kind=person_name_spelling.kind,
                note=person_name_spelling.note,
            )
        )
    return person_id_to_name_spellings


def _get_name_variants(
    memberships: list[Speaker],
    canonical_name: str,
    name_spellings: list[PersonNameSpellingData],
) -> list[str]:
    spellings = {name_spelling.spelling for name_spelling in name_spellings}
    return sorted(
        {
            membership.name
            for membership in memberships
            if membership.name != canonical_name
            and membership.name.split(_NAME_SUFFIX_SEPARATOR)[0] not in spellings
        }
    )


def _get_matching_memberships(
    parliament_number: Optional[int],
    party: Optional[str],
    constituency: Optional[str],
    session: Session,
) -> list[Speaker]:
    if parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER:
        return CRUDMembership(session).get_all_filtered(None, True, party, constituency)
    return CRUDMembership(session).get_all_filtered(
        parliament_number, None, party, constituency
    )


@dataclass(frozen=True)
class _AssemblyTermMembership:
    membership: Speaker
    election_year: int
    party: str
    first_sitting_date: date
    last_sitting_date: date
    present_count: int
    absent_count: int
    address_count: int
    constituencies: list[str]


def _get_party_affiliation_sort_key(
    party_affiliation: PartyAffiliation,
) -> tuple[date, int]:
    return (party_affiliation.started_on, party_affiliation.id)


def _get_party_on_date(
    speaker_party: str, party_affiliations: list[PartyAffiliation], on_date: date
) -> str:
    started_party_affiliations = [
        party_affiliation
        for party_affiliation in party_affiliations
        if party_affiliation.started_on <= on_date
    ]
    if not started_party_affiliations:
        return speaker_party
    return max(started_party_affiliations, key=_get_party_affiliation_sort_key).party


def _get_assembly_term_member_memberships(
    membership: Speaker,
    attendances: list[Attendance],
    sitting_id_to_sitting_date: dict[int, date],
    election_year_to_first_sitting_date: dict[int, date],
    election_year_to_last_sitting_date: dict[int, date],
    party_affiliations: list[PartyAffiliation],
) -> list[_AssemblyTermMembership]:
    election_year_to_attendances: dict[int, list[Attendance]] = {}
    election_year_to_sitting_dates: dict[int, list[date]] = {}
    for attendance in attendances:
        if attendance.sitting_id is None:
            continue
        sitting_date = sitting_id_to_sitting_date[attendance.sitting_id]
        election_year = get_validated_legislative_assembly_election_year(
            get_legislative_assembly_election_year(
                sitting_date,
                election_year_to_first_sitting_date,
                election_year_to_last_sitting_date,
            )
        )
        election_year_to_attendances.setdefault(election_year, []).append(attendance)
        election_year_to_sitting_dates.setdefault(election_year, []).append(
            sitting_date
        )
    return [
        _AssemblyTermMembership(
            membership=membership,
            election_year=election_year,
            party=_get_party_on_date(
                membership.party,
                party_affiliations,
                min(election_year_to_sitting_dates[election_year]),
            ),
            first_sitting_date=min(election_year_to_sitting_dates[election_year]),
            last_sitting_date=max(election_year_to_sitting_dates[election_year]),
            present_count=sum(
                1
                for attendance in election_year_to_attendances[election_year]
                if attendance.is_present
            ),
            absent_count=sum(
                1
                for attendance in election_year_to_attendances[election_year]
                if not attendance.is_present
            ),
            address_count=0,
            constituencies=list(
                dict.fromkeys(
                    attendance.location_name
                    for attendance in election_year_to_attendances[election_year]
                    if attendance.location_name is not None
                )
            ),
        )
        for election_year in sorted(election_year_to_attendances)
    ]


def _get_assembly_term_head_of_state_memberships(
    membership: Speaker,
    sitting_dates: list[date],
    election_year_to_first_sitting_date: dict[int, date],
    election_year_to_last_sitting_date: dict[int, date],
    party_affiliations: list[PartyAffiliation],
) -> list[_AssemblyTermMembership]:
    election_year_to_sitting_dates: dict[int, list[date]] = {}
    for sitting_date in sitting_dates:
        election_year = get_validated_legislative_assembly_election_year(
            get_legislative_assembly_election_year(
                sitting_date,
                election_year_to_first_sitting_date,
                election_year_to_last_sitting_date,
            )
        )
        election_year_to_sitting_dates.setdefault(election_year, []).append(
            sitting_date
        )
    return [
        _AssemblyTermMembership(
            membership=membership,
            election_year=election_year,
            party=_get_party_on_date(
                membership.party,
                party_affiliations,
                min(election_year_to_sitting_dates[election_year]),
            ),
            first_sitting_date=min(election_year_to_sitting_dates[election_year]),
            last_sitting_date=max(election_year_to_sitting_dates[election_year]),
            present_count=0,
            absent_count=0,
            address_count=len(set(election_year_to_sitting_dates[election_year])),
            constituencies=[],
        )
        for election_year in sorted(election_year_to_sitting_dates)
    ]


def _get_membership_id_to_assembly_term_memberships(
    memberships: list[Speaker],
    party_affiliations: list[PartyAffiliation],
    legislative_assemblies: list[LegislativeAssembly],
    session: Session,
) -> dict[int, list[_AssemblyTermMembership]]:
    election_year_to_first_sitting_date = {
        legislative_assembly.election_year: legislative_assembly.first_sitting_date
        for legislative_assembly in legislative_assemblies
    }
    election_year_to_last_sitting_date = {
        legislative_assembly.election_year: legislative_assembly.last_sitting_date
        for legislative_assembly in legislative_assemblies
    }
    candidate_memberships = [
        membership
        for membership in memberships
        if membership.parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
        or membership.parliament_number == _FIRST_PARLIAMENT_NUMBER
    ]
    member_ids = [
        membership.id for membership in candidate_memberships if membership.is_member
    ]
    head_of_state_ids = [
        membership.id
        for membership in candidate_memberships
        if not membership.is_member
    ]
    attendances = CRUDAttendance(
        session
    ).get_all_by_membership_ids_and_sitting_date_before(
        member_ids, _FIRST_PARLIAMENT_FIRST_SITTING_DATE
    )
    sitting_id_to_sitting_date = CRUDAttendance(
        session
    ).get_sitting_id_to_sitting_date_by_membership_ids_and_sitting_date_before(
        member_ids, _FIRST_PARLIAMENT_FIRST_SITTING_DATE
    )
    membership_id_to_sitting_dates = CRUDSpeech(
        session
    ).get_membership_id_to_sitting_dates_by_membership_ids_and_sitting_date_before(
        head_of_state_ids, _FIRST_PARLIAMENT_FIRST_SITTING_DATE
    )
    membership_id_to_attendances: dict[int, list[Attendance]] = {}
    for attendance in attendances:
        if attendance.speaker_id is None:
            continue
        membership_id_to_attendances.setdefault(attendance.speaker_id, []).append(
            attendance
        )
    membership_id_to_party_affiliation_rows: dict[int, list[PartyAffiliation]] = {}
    for party_affiliation in party_affiliations:
        membership_id_to_party_affiliation_rows.setdefault(
            party_affiliation.speaker_id, []
        ).append(party_affiliation)
    membership_id_to_assembly_term_memberships: dict[
        int, list[_AssemblyTermMembership]
    ] = {}
    for membership in candidate_memberships:
        if membership.is_member:
            membership_id_to_assembly_term_memberships[membership.id] = (
                _get_assembly_term_member_memberships(
                    membership,
                    membership_id_to_attendances.get(membership.id, []),
                    sitting_id_to_sitting_date,
                    election_year_to_first_sitting_date,
                    election_year_to_last_sitting_date,
                    membership_id_to_party_affiliation_rows.get(membership.id, []),
                )
            )
            continue
        membership_id_to_assembly_term_memberships[membership.id] = (
            _get_assembly_term_head_of_state_memberships(
                membership,
                membership_id_to_sitting_dates.get(membership.id, []),
                election_year_to_first_sitting_date,
                election_year_to_last_sitting_date,
                membership_id_to_party_affiliation_rows.get(membership.id, []),
            )
        )
    return membership_id_to_assembly_term_memberships


def _get_membership_index_to_party_affiliations(
    party_affiliations: list[PartyAffiliationData], period_starts: list[date]
) -> dict[int, list[PartyAffiliationData]]:
    earliest_membership_index = period_starts.index(min(period_starts))
    membership_index_to_party_affiliations: dict[int, list[PartyAffiliationData]] = {}
    for party_affiliation in party_affiliations:
        started_membership_indexes = [
            started_membership_index
            for started_membership_index, period_start in enumerate(period_starts)
            if period_start <= party_affiliation.started_on
        ]
        if not started_membership_indexes:
            membership_index_to_party_affiliations.setdefault(
                earliest_membership_index, []
            ).append(party_affiliation)
            continue
        membership_index = max(
            started_membership_indexes,
            key=period_starts.__getitem__,
        )
        membership_index_to_party_affiliations.setdefault(membership_index, []).append(
            party_affiliation
        )
    return membership_index_to_party_affiliations


def _get_emitted_membership_index_to_party_affiliations(
    membership: Speaker,
    assembly_term_memberships: list[_AssemblyTermMembership],
    party_affiliations: list[PartyAffiliationData],
    election_year_to_polling_day: dict[int, date],
) -> dict[int, list[PartyAffiliationData]]:
    term_period_starts = [
        election_year_to_polling_day[assembly_term_membership.election_year]
        for assembly_term_membership in assembly_term_memberships
    ]
    if membership.parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER:
        return _get_membership_index_to_party_affiliations(
            party_affiliations, term_period_starts
        )
    return _get_membership_index_to_party_affiliations(
        party_affiliations,
        [_FIRST_PARLIAMENT_FIRST_SITTING_DATE, *term_period_starts],
    )


def _get_parliament_membership_data(
    membership: Speaker,
    party_affiliations: list[PartyAffiliationData],
    is_sitting: bool,
    constituencies: list[str],
    first_sitting_date: Optional[date],
    last_sitting_date: Optional[date],
) -> MembershipData:
    return MembershipData(
        parliament_number=membership.parliament_number,
        legislative_assembly_election_year=None,
        party=membership.party,
        party_affiliations=party_affiliations,
        is_legislative_assembly=membership.is_legislative_assembly,
        is_member=membership.is_member,
        is_sitting=is_sitting,
        constituencies=constituencies,
        first_sitting_date=first_sitting_date,
        last_sitting_date=last_sitting_date,
    )


def _get_assembly_term_membership_data(
    assembly_term_membership: _AssemblyTermMembership,
    party_affiliations: list[PartyAffiliationData],
    is_sitting: bool,
) -> MembershipData:
    return MembershipData(
        parliament_number=_LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
        legislative_assembly_election_year=assembly_term_membership.election_year,
        party=assembly_term_membership.party,
        party_affiliations=party_affiliations,
        is_legislative_assembly=True,
        is_member=assembly_term_membership.membership.is_member,
        is_sitting=is_sitting,
        constituencies=assembly_term_membership.constituencies,
        first_sitting_date=assembly_term_membership.first_sitting_date,
        last_sitting_date=assembly_term_membership.last_sitting_date,
    )


def _get_membership_datas(
    membership: Speaker,
    assembly_term_memberships: list[_AssemblyTermMembership],
    party_affiliations: list[PartyAffiliationData],
    election_year_to_polling_day: dict[int, date],
    is_sitting: bool,
    constituencies: list[str],
    first_sitting_date: Optional[date],
    last_sitting_date: Optional[date],
) -> list[MembershipData]:
    if not assembly_term_memberships:
        return [
            _get_parliament_membership_data(
                membership,
                party_affiliations,
                is_sitting,
                constituencies,
                first_sitting_date,
                last_sitting_date,
            )
        ]
    membership_index_to_party_affiliations = (
        _get_emitted_membership_index_to_party_affiliations(
            membership,
            assembly_term_memberships,
            party_affiliations,
            election_year_to_polling_day,
        )
    )
    if membership.parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER:
        return [
            _get_assembly_term_membership_data(
                assembly_term_membership,
                membership_index_to_party_affiliations.get(membership_index, []),
                is_sitting,
            )
            for membership_index, assembly_term_membership in enumerate(
                assembly_term_memberships
            )
        ]
    return [
        _get_parliament_membership_data(
            membership,
            membership_index_to_party_affiliations.get(0, []),
            is_sitting,
            constituencies,
            first_sitting_date,
            last_sitting_date,
        ),
        *[
            _get_assembly_term_membership_data(
                assembly_term_membership,
                membership_index_to_party_affiliations.get(term_index + 1, []),
                is_sitting,
            )
            for term_index, assembly_term_membership in enumerate(
                assembly_term_memberships
            )
        ],
    ]


def _get_membership_sort_key(membership_data: MembershipData) -> tuple[int, int, bool]:
    if membership_data.legislative_assembly_election_year is None:
        return (membership_data.parliament_number, 0, not membership_data.is_member)
    return (
        membership_data.parliament_number,
        membership_data.legislative_assembly_election_year,
        not membership_data.is_member,
    )


def _get_report_legislative_assembly_election_year(
    parliament_number: int,
    sitting_date: datetime,
    election_year_to_first_sitting_date: dict[int, date],
    election_year_to_last_sitting_date: dict[int, date],
) -> Optional[int]:
    if parliament_number != _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER:
        return None
    return get_validated_legislative_assembly_election_year(
        get_legislative_assembly_election_year(
            sitting_date.date(),
            election_year_to_first_sitting_date,
            election_year_to_last_sitting_date,
        )
    )


def _get_parliament_number_and_election_year_to_speech_count(
    membership_ids: list[int],
    election_year_to_first_sitting_date: dict[int, date],
    election_year_to_last_sitting_date: dict[int, date],
    session: Session,
) -> dict[tuple[int, Optional[int]], int]:
    report_id_to_speech_count = CRUDSpeech(
        session
    ).get_report_id_to_speech_count_by_membership_ids(membership_ids)
    report_id_to_parliament_number = CRUDReport(
        session
    ).get_id_to_parliament_number_by_ids(list(report_id_to_speech_count))
    report_id_to_sitting_date = CRUDReport(session).get_id_to_sitting_date_by_ids(
        list(report_id_to_speech_count)
    )
    parliament_number_and_election_year_to_speech_count: dict[
        tuple[int, Optional[int]], int
    ] = {}
    for report_id, parliament_number in report_id_to_parliament_number.items():
        parliament_number_and_election_year = (
            parliament_number,
            _get_report_legislative_assembly_election_year(
                parliament_number,
                report_id_to_sitting_date[report_id],
                election_year_to_first_sitting_date,
                election_year_to_last_sitting_date,
            ),
        )
        parliament_number_and_election_year_to_speech_count[
            parliament_number_and_election_year
        ] = (
            parliament_number_and_election_year_to_speech_count.get(
                parliament_number_and_election_year, 0
            )
            + report_id_to_speech_count[report_id]
        )
    return parliament_number_and_election_year_to_speech_count


def _get_parliament_number_and_election_year_to_questions_asked_count(
    membership_ids: list[int],
    election_year_to_first_sitting_date: dict[int, date],
    election_year_to_last_sitting_date: dict[int, date],
    session: Session,
) -> dict[tuple[int, Optional[int]], int]:
    report_ids = CRUDReportAsker(session).get_all_report_ids_by_membership_ids(
        membership_ids
    )
    report_id_to_parliament_number = CRUDReport(
        session
    ).get_id_to_parliament_number_by_ids(report_ids)
    report_id_to_sitting_date = CRUDReport(session).get_id_to_sitting_date_by_ids(
        report_ids
    )
    parliament_number_and_election_year_to_questions_asked_count: dict[
        tuple[int, Optional[int]], int
    ] = {}
    for report_id, parliament_number in report_id_to_parliament_number.items():
        parliament_number_and_election_year = (
            parliament_number,
            _get_report_legislative_assembly_election_year(
                parliament_number,
                report_id_to_sitting_date[report_id],
                election_year_to_first_sitting_date,
                election_year_to_last_sitting_date,
            ),
        )
        parliament_number_and_election_year_to_questions_asked_count[
            parliament_number_and_election_year
        ] = (
            parliament_number_and_election_year_to_questions_asked_count.get(
                parliament_number_and_election_year, 0
            )
            + 1
        )
    return parliament_number_and_election_year_to_questions_asked_count


def _get_parliament_number_and_election_year_to_attendance_count(
    parliament_number_to_count: dict[int, int],
    election_year_to_count: dict[int, int],
) -> dict[tuple[int, Optional[int]], int]:
    parliament_number_and_election_year_to_count: dict[
        tuple[int, Optional[int]], int
    ] = {
        (parliament_number, None): count
        for parliament_number, count in parliament_number_to_count.items()
        if parliament_number != _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    }
    for election_year, count in election_year_to_count.items():
        parliament_number_and_election_year_to_count[
            (_LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER, election_year)
        ] = count
    return parliament_number_and_election_year_to_count


def _get_election_year_to_present_count(
    assembly_term_memberships: list[_AssemblyTermMembership],
) -> dict[int, int]:
    election_year_to_present_count: dict[int, int] = {}
    for assembly_term_membership in assembly_term_memberships:
        election_year_to_present_count[assembly_term_membership.election_year] = (
            election_year_to_present_count.get(
                assembly_term_membership.election_year, 0
            )
            + assembly_term_membership.present_count
        )
    return election_year_to_present_count


def _get_election_year_to_absent_count(
    assembly_term_memberships: list[_AssemblyTermMembership],
) -> dict[int, int]:
    election_year_to_absent_count: dict[int, int] = {}
    for assembly_term_membership in assembly_term_memberships:
        election_year_to_absent_count[assembly_term_membership.election_year] = (
            election_year_to_absent_count.get(assembly_term_membership.election_year, 0)
            + assembly_term_membership.absent_count
        )
    return election_year_to_absent_count


def _get_parliament_count_sort_key(
    parliament_number_and_election_year: tuple[int, Optional[int]],
) -> tuple[int, int]:
    parliament_number, election_year = parliament_number_and_election_year
    if election_year is None:
        return (parliament_number, 0)
    return (parliament_number, election_year)


def validate_person_exists(person_id: int, session: Session) -> None:
    _get_validated_person(person_id, session)


def validate_person_filters_exist(
    party: Optional[str], constituency: Optional[str], session: Session
) -> None:
    if party is not None and not _get_matching_memberships(None, party, None, session):
        raise PersonPartyNotFoundException
    if constituency is not None and not _get_matching_memberships(
        None, None, constituency, session
    ):
        raise SearchConstituencyNotFoundException


def _get_uncached_all_persons(
    parliament_number: Optional[int],
    party: Optional[str],
    constituency: Optional[str],
    session: Session,
) -> GetAllPersonsResponse:
    matching_memberships = _get_matching_memberships(
        parliament_number, party, constituency, session
    )
    person_ids = sorted(
        {
            membership.person_id
            for membership in matching_memberships
            if membership.person_id is not None
        }
    )
    # NOTE: sorted here, not by the database, because its collation skips spaces and punctuation, which put "Abdullah Bin Tarmugi" before "Abdul Muhaimin Abdul Malik" and "A.J. Braga" among the names that start "Ah"
    persons = sorted(
        CRUDPerson(session).get_by_ids(person_ids), key=_get_person_sort_key
    )
    memberships = CRUDMembership(session).get_all_by_person_ids(person_ids)
    membership_ids = [membership.id for membership in memberships]
    party_affiliations = CRUDPartyAffiliation(session).get_all_by_membership_ids(
        membership_ids
    )
    membership_id_to_party_affiliations = _get_membership_id_to_party_affiliations(
        party_affiliations, session
    )
    legislative_assemblies = CRUDLegislativeAssembly(session).get_all()
    election_year_to_polling_day = {
        legislative_assembly.election_year: legislative_assembly.polling_day
        for legislative_assembly in legislative_assemblies
    }
    membership_id_to_assembly_term_memberships = (
        _get_membership_id_to_assembly_term_memberships(
            memberships, party_affiliations, legislative_assemblies, session
        )
    )
    membership_id_to_location_names = CRUDAttendance(
        session
    ).get_membership_id_to_location_names_by_membership_ids_in_own_parliament(
        membership_ids
    )
    sitting_membership_ids = set(
        CRUDAttendance(session).get_all_membership_ids_at_max_sitting_date()
    )
    membership_id_to_first_sitting_date = CRUDAttendance(
        session
    ).get_membership_id_to_first_sitting_date_by_membership_ids_in_own_parliament(
        membership_ids
    )
    membership_id_to_last_sitting_date = CRUDAttendance(
        session
    ).get_membership_id_to_last_sitting_date_by_membership_ids_in_own_parliament(
        membership_ids
    )
    person_id_to_name_spellings = _get_person_id_to_name_spellings(person_ids, session)
    person_id_to_memberships: dict[int, list[Speaker]] = {}
    for membership in memberships:
        person_id_to_memberships.setdefault(membership.person_id, []).append(membership)
    return GetAllPersonsResponse(
        persons=[
            PersonData(
                person_id=person.id,
                person_slug=get_person_slug(person.canonical_name),
                canonical_name=person.canonical_name,
                name_variants=_get_name_variants(
                    person_id_to_memberships.get(person.id, []),
                    person.canonical_name,
                    person_id_to_name_spellings.get(person.id, []),
                ),
                name_spellings=person_id_to_name_spellings.get(person.id, []),
                memberships=sorted(
                    [
                        membership_data
                        for membership in person_id_to_memberships.get(person.id, [])
                        for membership_data in _get_membership_datas(
                            membership,
                            membership_id_to_assembly_term_memberships.get(
                                membership.id, []
                            ),
                            membership_id_to_party_affiliations.get(membership.id, []),
                            election_year_to_polling_day,
                            membership.id in sitting_membership_ids,
                            membership_id_to_location_names.get(membership.id, []),
                            membership_id_to_first_sitting_date.get(membership.id),
                            membership_id_to_last_sitting_date.get(membership.id),
                        )
                    ],
                    key=_get_membership_sort_key,
                ),
            )
            for person in persons
        ]
    )


def fill_all_persons_cache(session: Session) -> None:
    global _cached_all_persons
    _cached_all_persons = _get_uncached_all_persons(None, None, None, session)


def get_all_persons(
    parliament_number: Optional[int],
    party: Optional[str],
    constituency: Optional[str],
    session: Session,
) -> GetAllPersonsResponse:
    global _cached_all_persons
    cached_all_persons = _cached_all_persons
    if cached_all_persons is None:
        cached_all_persons = _get_uncached_all_persons(None, None, None, session)
        _cached_all_persons = cached_all_persons
    if parliament_number is None and party is None and constituency is None:
        return cached_all_persons
    matching_person_ids = {
        membership.person_id
        for membership in _get_matching_memberships(
            parliament_number, party, constituency, session
        )
        if membership.person_id is not None
    }
    matching_persons = [
        person
        for person in cached_all_persons.persons
        if person.person_id in matching_person_ids
    ]
    if len(matching_persons) != len(matching_person_ids):
        return _get_uncached_all_persons(
            parliament_number, party, constituency, session
        )
    return GetAllPersonsResponse(persons=matching_persons)


def _get_parliament_person_membership_data(
    membership: Speaker,
    party_affiliations: list[PartyAffiliationData],
    is_sitting: bool,
    constituencies: list[str],
    first_sitting_date: Optional[date],
    last_sitting_date: Optional[date],
    present_count: int,
    absent_count: int,
) -> PersonMembershipData:
    return PersonMembershipData(
        parliament_number=membership.parliament_number,
        legislative_assembly_election_year=None,
        party=membership.party,
        party_affiliations=party_affiliations,
        is_legislative_assembly=membership.is_legislative_assembly,
        is_member=membership.is_member,
        is_sitting=is_sitting,
        constituencies=constituencies,
        first_sitting_date=first_sitting_date,
        last_sitting_date=last_sitting_date,
        present_count=present_count,
        absent_count=absent_count,
        address_count=0,
    )


def _get_assembly_term_person_membership_data(
    assembly_term_membership: _AssemblyTermMembership,
    party_affiliations: list[PartyAffiliationData],
    is_sitting: bool,
) -> PersonMembershipData:
    return PersonMembershipData(
        parliament_number=_LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
        legislative_assembly_election_year=assembly_term_membership.election_year,
        party=assembly_term_membership.party,
        party_affiliations=party_affiliations,
        is_legislative_assembly=True,
        is_member=assembly_term_membership.membership.is_member,
        is_sitting=is_sitting,
        constituencies=assembly_term_membership.constituencies,
        first_sitting_date=assembly_term_membership.first_sitting_date,
        last_sitting_date=assembly_term_membership.last_sitting_date,
        present_count=assembly_term_membership.present_count,
        absent_count=assembly_term_membership.absent_count,
        address_count=assembly_term_membership.address_count,
    )


def _get_person_membership_datas(
    membership: Speaker,
    assembly_term_memberships: list[_AssemblyTermMembership],
    party_affiliations: list[PartyAffiliationData],
    election_year_to_polling_day: dict[int, date],
    is_sitting: bool,
    constituencies: list[str],
    first_sitting_date: Optional[date],
    last_sitting_date: Optional[date],
    present_count: int,
    absent_count: int,
) -> list[PersonMembershipData]:
    if not assembly_term_memberships:
        return [
            _get_parliament_person_membership_data(
                membership,
                party_affiliations,
                is_sitting,
                constituencies,
                first_sitting_date,
                last_sitting_date,
                present_count,
                absent_count,
            )
        ]
    membership_index_to_party_affiliations = (
        _get_emitted_membership_index_to_party_affiliations(
            membership,
            assembly_term_memberships,
            party_affiliations,
            election_year_to_polling_day,
        )
    )
    if membership.parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER:
        return [
            _get_assembly_term_person_membership_data(
                assembly_term_membership,
                membership_index_to_party_affiliations.get(membership_index, []),
                is_sitting,
            )
            for membership_index, assembly_term_membership in enumerate(
                assembly_term_memberships
            )
        ]
    return [
        _get_parliament_person_membership_data(
            membership,
            membership_index_to_party_affiliations.get(0, []),
            is_sitting,
            constituencies,
            first_sitting_date,
            last_sitting_date,
            present_count,
            absent_count,
        ),
        *[
            _get_assembly_term_person_membership_data(
                assembly_term_membership,
                membership_index_to_party_affiliations.get(term_index + 1, []),
                is_sitting,
            )
            for term_index, assembly_term_membership in enumerate(
                assembly_term_memberships
            )
        ],
    ]


def _get_person_membership_sort_key(
    person_membership_data: PersonMembershipData,
) -> tuple[int, int, bool]:
    if person_membership_data.legislative_assembly_election_year is None:
        return (
            person_membership_data.parliament_number,
            0,
            not person_membership_data.is_member,
        )
    return (
        person_membership_data.parliament_number,
        person_membership_data.legislative_assembly_election_year,
        not person_membership_data.is_member,
    )


def get_person(person_id: int, session: Session) -> GetPersonResponse:
    person = _get_validated_person(person_id, session)
    memberships = CRUDMembership(session).get_all_by_person_id(person_id)
    membership_ids = [membership.id for membership in memberships]
    party_affiliations = CRUDPartyAffiliation(session).get_all_by_membership_ids(
        membership_ids
    )
    membership_id_to_party_affiliations = _get_membership_id_to_party_affiliations(
        party_affiliations, session
    )
    legislative_assemblies = CRUDLegislativeAssembly(session).get_all()
    election_year_to_polling_day = {
        legislative_assembly.election_year: legislative_assembly.polling_day
        for legislative_assembly in legislative_assemblies
    }
    election_year_to_first_sitting_date = {
        legislative_assembly.election_year: legislative_assembly.first_sitting_date
        for legislative_assembly in legislative_assemblies
    }
    election_year_to_last_sitting_date = {
        legislative_assembly.election_year: legislative_assembly.last_sitting_date
        for legislative_assembly in legislative_assemblies
    }
    membership_id_to_assembly_term_memberships = (
        _get_membership_id_to_assembly_term_memberships(
            memberships, party_affiliations, legislative_assemblies, session
        )
    )
    assembly_term_memberships = [
        assembly_term_membership
        for membership_assembly_term_memberships in (
            membership_id_to_assembly_term_memberships.values()
        )
        for assembly_term_membership in membership_assembly_term_memberships
    ]
    membership_id_to_location_names = CRUDAttendance(
        session
    ).get_membership_id_to_location_names_by_membership_ids_in_own_parliament(
        membership_ids
    )
    sitting_membership_ids = set(
        CRUDAttendance(session).get_all_membership_ids_at_max_sitting_date()
    )
    parliament_number_and_election_year_to_speech_count = (
        _get_parliament_number_and_election_year_to_speech_count(
            membership_ids,
            election_year_to_first_sitting_date,
            election_year_to_last_sitting_date,
            session,
        )
    )
    parliament_number_and_election_year_to_questions_asked_count = (
        _get_parliament_number_and_election_year_to_questions_asked_count(
            membership_ids,
            election_year_to_first_sitting_date,
            election_year_to_last_sitting_date,
            session,
        )
    )
    parliament_number_and_election_year_to_present_count = (
        _get_parliament_number_and_election_year_to_attendance_count(
            CRUDAttendance(
                session
            ).get_parliament_number_to_count_by_membership_ids_and_is_present(
                membership_ids, True
            ),
            _get_election_year_to_present_count(assembly_term_memberships),
        )
    )
    parliament_number_and_election_year_to_absent_count = (
        _get_parliament_number_and_election_year_to_attendance_count(
            CRUDAttendance(
                session
            ).get_parliament_number_to_count_by_membership_ids_and_is_present(
                membership_ids, False
            ),
            _get_election_year_to_absent_count(assembly_term_memberships),
        )
    )
    membership_id_to_first_sitting_date = CRUDAttendance(
        session
    ).get_membership_id_to_first_sitting_date_by_membership_ids_in_own_parliament(
        membership_ids
    )
    membership_id_to_last_sitting_date = CRUDAttendance(
        session
    ).get_membership_id_to_last_sitting_date_by_membership_ids_in_own_parliament(
        membership_ids
    )
    membership_id_to_present_count = CRUDAttendance(
        session
    ).get_membership_id_to_count_by_membership_ids_and_is_present_in_own_parliament(
        membership_ids, True
    )
    membership_id_to_absent_count = CRUDAttendance(
        session
    ).get_membership_id_to_count_by_membership_ids_and_is_present_in_own_parliament(
        membership_ids, False
    )
    parliament_numbers_and_election_years = sorted(
        set(parliament_number_and_election_year_to_speech_count)
        | set(parliament_number_and_election_year_to_questions_asked_count)
        | set(parliament_number_and_election_year_to_present_count)
        | set(parliament_number_and_election_year_to_absent_count),
        key=_get_parliament_count_sort_key,
    )
    name_spellings = _get_person_id_to_name_spellings([person_id], session).get(
        person_id, []
    )
    return GetPersonResponse(
        person_id=person.id,
        person_slug=get_person_slug(person.canonical_name),
        canonical_name=person.canonical_name,
        name_variants=_get_name_variants(
            memberships, person.canonical_name, name_spellings
        ),
        name_spellings=name_spellings,
        memberships=sorted(
            [
                person_membership_data
                for membership in memberships
                for person_membership_data in _get_person_membership_datas(
                    membership,
                    membership_id_to_assembly_term_memberships.get(membership.id, []),
                    membership_id_to_party_affiliations.get(membership.id, []),
                    election_year_to_polling_day,
                    membership.id in sitting_membership_ids,
                    membership_id_to_location_names.get(membership.id, []),
                    membership_id_to_first_sitting_date.get(membership.id),
                    membership_id_to_last_sitting_date.get(membership.id),
                    membership_id_to_present_count.get(membership.id, 0),
                    membership_id_to_absent_count.get(membership.id, 0),
                )
            ],
            key=_get_person_membership_sort_key,
        ),
        parliament_counts=[
            ParliamentCountData(
                parliament_number=parliament_number,
                legislative_assembly_election_year=election_year,
                speech_count=parliament_number_and_election_year_to_speech_count.get(
                    (parliament_number, election_year), 0
                ),
                questions_asked_count=parliament_number_and_election_year_to_questions_asked_count.get(
                    (parliament_number, election_year), 0
                ),
                present_count=parliament_number_and_election_year_to_present_count.get(
                    (parliament_number, election_year), 0
                ),
                absent_count=parliament_number_and_election_year_to_absent_count.get(
                    (parliament_number, election_year), 0
                ),
            )
            for (
                parliament_number,
                election_year,
            ) in parliament_numbers_and_election_years
        ],
    )


def get_person_reports(
    person_id: int,
    page: int,
    page_size: int,
    report_filter: Optional[PersonReportFilter],
    report_type: Optional[ReportType],
    session: Session,
) -> GetPersonReportsResponse:
    person = _get_validated_person(person_id, session)
    membership_ids = [
        membership.id
        for membership in CRUDMembership(session).get_all_by_person_id(person.id)
    ]
    report_id_to_speech_count = CRUDSpeech(
        session
    ).get_report_id_to_speech_count_by_membership_ids(membership_ids)
    taken_down_report_ids = get_taken_down_report_ids(session)
    visible_report_ids = set(report_id_to_speech_count).difference(
        taken_down_report_ids
    )
    asked_report_ids = set(
        CRUDReportAsker(session).get_all_report_ids_by_membership_ids(membership_ids)
    ).difference(taken_down_report_ids)
    listed_report_ids = (
        asked_report_ids
        if report_filter == PersonReportFilter.ASKED
        else visible_report_ids
    )
    if report_type is None:
        report_ids = CRUDReport(session).get_all_ids_by_ids(
            list(listed_report_ids),
            limit=page_size + 1,
            offset=(page - 1) * page_size,
        )
    else:
        report_ids = CRUDReport(session).get_all_ids_by_ids_and_report_type(
            list(listed_report_ids),
            report_type,
            limit=page_size + 1,
            offset=(page - 1) * page_size,
        )
    report_type_to_count = CRUDReport(session).get_report_type_to_count_by_ids(
        list(visible_report_ids)
    )
    page_report_ids = report_ids[:page_size]
    report_id_to_first_speech_ordinal = CRUDSpeech(
        session
    ).get_report_id_to_first_speech_ordinal_by_membership_ids_and_report_ids(
        membership_ids, page_report_ids
    )
    report_id_to_report = {
        report.id: report for report in CRUDReport(session).get_by_ids(page_report_ids)
    }
    sprs_report_id_to_division_count = CRUDDivision(
        session
    ).get_sprs_report_id_to_count_by_sprs_report_ids(
        [report.report_id for report in report_id_to_report.values()]
    )
    return GetPersonReportsResponse(
        reports=[
            PersonReportData(
                report_slug=get_report_slug(report_id_to_report[report_id].report_id),
                title=report_id_to_report[report_id].title,
                subtitle=report_id_to_report[report_id].subtitle or "",
                report_type=report_id_to_report[report_id].report_type,
                sitting_date=report_id_to_report[report_id].sitting_date.date(),
                parliament_number=report_id_to_report[report_id].parliament_number,
                speech_count=report_id_to_speech_count.get(report_id, 0),
                first_speech_ordinal=report_id_to_first_speech_ordinal.get(report_id),
                division_count=sprs_report_id_to_division_count.get(
                    report_id_to_report[report_id].report_id, 0
                ),
            )
            for report_id in page_report_ids
        ],
        page=page,
        page_size=page_size,
        has_next_page=len(report_ids) > page_size,
        total_count=len(visible_report_ids),
        questions_asked_count=len(asked_report_ids),
        type_counts=[
            ReportTypeCountData(report_type=counted_report_type, count=count)
            for counted_report_type, count in sorted(
                report_type_to_count.items(), key=lambda item: (-item[1], item[0])
            )
        ],
    )


def get_person_path_of_old_id(old_person_id: int, session: Session) -> Optional[str]:
    person_redirect = CRUDPersonRedirect(session).get(old_person_id)
    if person_redirect is None:
        return None
    person = CRUDPerson(session).get(person_redirect.person_id)
    if person is None:
        return None
    return f"{PERSON_PATH_PREFIX}{person.id}-{get_person_slug(person.canonical_name)}"
