import re
from dataclasses import dataclass
from datetime import date
from enum import IntEnum
from string import punctuation
from typing import Optional

from sqlmodel import Session

from crud.attendance_office import CRUDAttendanceOffice
from crud.legislative_assembly import CRUDLegislativeAssembly
from crud.membership import CRUDMembership
from crud.ministry import CRUDMinistry
from crud.minutes import CRUDMinutes
from crud.minutes_attendance_office import CRUDMinutesAttendanceOffice
from crud.office_printed_range import CRUDOfficePrintedRange
from crud.office_title_ministry import CRUDOfficeTitleMinistry
from crud.person import CRUDPerson
from crud.report import CRUDReport
from crud.report_participant import CRUDReportParticipant
from crud.report_put_to import CRUDReportPutTo
from database.attendance_office import AttendanceOffice
from database.legislative_assembly import LegislativeAssembly
from database.ministry import Ministry
from database.ministry_see_also import MinistrySeeAlso
from database.office_printed_range import OfficePrintedRange
from database.person import Person
from database.report import Report
from database.report_participant import ReportParticipant
from database.report_put_to import ReportPutTo
from database.speaker import Speaker
from enums import (
    MinistryQuestionRelation,
    MinistrySeeAlsoDirection,
    MinistrySeeAlsoKind,
    OfficeMisreadNeighbourSide,
    ParticipantRole,
)
from exceptions.legislative_assembly import (
    LegislativeAssemblySittingOutsideTermsException,
)
from exceptions.office import (
    OfficeMembershipNotFoundException,
    OfficeMinistryNotFoundException,
)
from exceptions.person import PersonNotFoundException
from exceptions.report import ReportNotFoundException, ReportTakenDownException
from middleware.membership import get_membership_id_to_person
from middleware.ministry_page import (
    MinistryPage,
    MinistryPageKind,
    MinistryPagePart,
    MinistryPageReading,
    fill_ministry_page_reading_cache,
    get_ministry_page_by_name_and_date,
    get_ministry_page_by_slug,
    get_ministry_page_ministry_ids,
    get_ministry_page_reading,
    is_ministry_page_printed_at,
)
from middleware.office_lane_range import OfficeLaneRange
from middleware.takedown import (
    get_taken_down_report_ids,
    is_report_slug_taken_down,
)
from schemas.office import (
    AnsweredByData,
    GetAllMinistriesResponse,
    GetMembershipPrintedRangesResponse,
    GetMinistryQuestionsResponse,
    GetMinistryResponse,
    GetPersonPrintedRangesResponse,
    GetReportOfficesResponse,
    MinistryIndexEntryData,
    MinistryIndexHolderData,
    MinistryIndexRenameData,
    MinistryPageHolderData,
    MinistryPrintedNameData,
    MinistryQuestionData,
    MinistryReferenceData,
    MinistryRenameData,
    MinistrySeeAlsoData,
    MinutesTitleData,
    OfficeLaneData,
    OfficeMisreadData,
    PersonPrintedRangesMembershipData,
    PrintedRangeData,
    PrintEvidenceData,
    PutToData,
)
from utils.effective_date import get_effective_date
from utils.office_lane import OfficeLane, get_office_lanes
from utils.person_slug import get_person_slug
from utils.report_slug import get_report_id_candidates, get_report_slug
from utils.sitting_date import ONE_DAY

_LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER = 0
_FIRST_PARLIAMENT_NUMBER = 1
_FIRST_PARLIAMENT_FIRST_SITTING_DATE = date(1965, 12, 8)
_MISREAD_RANGE_MAX_SITTING_COUNT = 3
_MISREAD_WORD_MAX_SITTING_COUNT = 10
_BRACKETED_QUALIFIER = re.compile(r"\(([^()]+)\)")
_WHITESPACE_RUN = re.compile(r"\s+")
_QUALIFIER_SPACE = " "
_PRIME_MINISTERS_OFFICE_NAME = "Prime Minister's Office"
_STRUCTURE_MENU_OFFICE_NAMES = (
    "Speaker",
    "Deputy Speaker",
    "Leader of the House",
    "Deputy Leader of the House",
    "Leader of the Opposition",
    "Government Whip",
    "Deputy Government Whip",
)
_LEADER_OF_THE_OPPOSITION_NAME = "Leader of the Opposition"
# NOTE: PMO statements of 15 and 21 January 2026; the one date the record does not print
_LEADER_OF_THE_OPPOSITION_VACANT_SINCE_DATE = date(2026, 1, 15)
_PRIME_MINISTER_ROLE = "Prime Minister"
_SENIOR_MINISTER_ROLE = "Senior Minister"
_COORDINATING_MINISTER_ROLE = "Coordinating Minister"
_MINISTER_IN_CHARGE_ROLE = "Minister-in-charge"
_MINISTER_ROLE = "Minister"
_ACTING_MINISTER_ROLE = "Acting Minister"
_ACTING_PREFIX = "Acting "
# NOTE: matches First and Second Deputy Prime Minister too
_DEPUTY_PRIME_MINISTER_ROLE_SUFFIX = "Deputy Prime Minister"
# NOTE: replaced whole and never mutated, so a request thread never reads a half-written answer
_cached_all_ministries: Optional[GetAllMinistriesResponse] = None
# NOTE: keyed by each page's own slug; replaced whole and never mutated, so a request thread never reads a half-built map
_cached_ministry_slug_to_ministry_response: dict[str, GetMinistryResponse] = {}


@dataclass(frozen=True)
class _MinutesTitlePrint:
    office_printed: str
    sitting_date: date


class _MinistryRank(IntEnum):
    PRIME_MINISTER = 0
    DEPUTY_PRIME_MINISTER = 1
    SENIOR_MINISTER = 2
    COORDINATING_MINISTER = 3
    MINISTER = 4


@dataclass(frozen=True)
class _IndexHolder:
    name: str
    role: str
    first_print_date: date


@dataclass(frozen=True)
class _RankedMinistryIndexEntry:
    rank: _MinistryRank
    entry: MinistryIndexEntryData


def _get_validated_report(report_slug: str, session: Session) -> Report:
    for report_id in get_report_id_candidates(report_slug):
        report = CRUDReport(session).get_by_report_id(report_id)
        if report is None:
            continue
        if is_report_slug_taken_down(report.report_id):
            raise ReportTakenDownException
        return report
    raise ReportNotFoundException


def _get_validated_ministry(ministry_id: int, session: Session) -> Ministry:
    ministry = CRUDMinistry(session).get(ministry_id)
    if ministry is None:
        raise OfficeMinistryNotFoundException
    return ministry


def _get_validated_person(person_id: int, session: Session) -> Person:
    person = CRUDPerson(session).get(person_id)
    if person is None:
        raise PersonNotFoundException
    return person


def _get_validated_membership(membership_id: int, session: Session) -> Speaker:
    membership = CRUDMembership(session).get(membership_id)
    if membership is None:
        raise OfficeMembershipNotFoundException
    return membership


def _get_office_printed_to_ministries(
    office_printeds: list[str], session: Session
) -> dict[str, list[MinistryReferenceData]]:
    office_title_ministries = CRUDOfficeTitleMinistry(
        session
    ).get_all_by_office_printeds(office_printeds)
    ministry_id_to_ministry = {
        ministry.id: ministry
        for ministry in CRUDMinistry(session).get_by_ids(
            [
                office_title_ministry.ministry_id
                for office_title_ministry in office_title_ministries
            ]
        )
    }
    office_printed_to_ministries: dict[str, list[MinistryReferenceData]] = {}
    for office_title_ministry in office_title_ministries:
        office_printed_to_ministries.setdefault(
            office_title_ministry.office_printed, []
        ).append(
            MinistryReferenceData(
                id=office_title_ministry.ministry_id,
                name=ministry_id_to_ministry[office_title_ministry.ministry_id].name,
            )
        )
    return office_printed_to_ministries


def _get_put_to_data(
    put_tos: list[ReportPutTo],
    office_printed_to_ministries: dict[str, list[MinistryReferenceData]],
) -> list[PutToData]:
    return [
        PutToData(
            ordinal=put_to.ordinal,
            office_printed=put_to.office_printed,
            printed_text=put_to.printed_text,
            ministries=office_printed_to_ministries.get(put_to.office_printed, []),
        )
        for put_to in put_tos
    ]


def _get_put_to_and_answered_by_office_printeds(
    put_tos: list[ReportPutTo], participants: list[ReportParticipant]
) -> list[str]:
    return list(
        {put_to.office_printed for put_to in put_tos}
        | {
            participant.office_printed
            for participant in participants
            if participant.office_printed is not None
        }
    )


def _get_answered_by_data(
    participants: list[ReportParticipant],
    office_printed_to_ministries: dict[str, list[MinistryReferenceData]],
) -> list[AnsweredByData]:
    return [
        AnsweredByData(
            ordinal=participant.ordinal,
            printed_name=participant.printed_name,
            membership_id=participant.speaker_id,
            office_printed=participant.office_printed or "",
            office_class=participant.office_class,
            answering_for_printed=participant.answering_for_printed or "",
            ministries=office_printed_to_ministries.get(
                participant.office_printed or "", []
            ),
        )
        for participant in participants
    ]


def _get_ministry_report_ids(
    ministry_id: int,
    relation: MinistryQuestionRelation,
    excluded_report_ids: list[int],
    limit: int,
    offset: int,
    session: Session,
) -> list[int]:
    if relation == MinistryQuestionRelation.PUT_TO:
        return CRUDReport(
            session
        ).get_all_ids_by_report_put_to_ministry_id_excluding_report_ids(
            ministry_id, excluded_report_ids, limit, offset
        )
    return CRUDReport(
        session
    ).get_all_ids_by_report_participant_role_and_ministry_id_excluding_report_ids(
        ParticipantRole.ANSWERER, ministry_id, excluded_report_ids, limit, offset
    )


def _get_ministry_report_count(
    ministry_id: int,
    relation: MinistryQuestionRelation,
    excluded_report_ids: list[int],
    session: Session,
) -> int:
    if relation == MinistryQuestionRelation.PUT_TO:
        return CRUDReport(
            session
        ).get_count_by_report_put_to_ministry_id_excluding_report_ids(
            ministry_id, excluded_report_ids
        )
    return CRUDReport(
        session
    ).get_count_by_report_participant_role_and_ministry_id_excluding_report_ids(
        ParticipantRole.ANSWERER, ministry_id, excluded_report_ids
    )


def _get_print_evidence_data(
    sitting_date: date, attendance_office: AttendanceOffice
) -> PrintEvidenceData:
    return PrintEvidenceData(
        sitting_date=sitting_date,
        entry_line_printed=attendance_office.entry_line_printed,
        source=attendance_office.source,
        extracted_at=attendance_office.extracted_at,
    )


def _get_attendance_office_id_to_attendance_office(
    printed_ranges: list[OfficePrintedRange], session: Session
) -> dict[int, AttendanceOffice]:
    return {
        attendance_office.id: attendance_office
        for attendance_office in CRUDAttendanceOffice(session).get_by_ids(
            [
                attendance_office_id
                for printed_range in printed_ranges
                for attendance_office_id in (
                    printed_range.first_attendance_office_id,
                    printed_range.last_attendance_office_id,
                )
            ]
        )
    }


def _get_title_words(office_printed: str) -> list[str]:
    stripped_words = (word.strip(punctuation) for word in office_printed.split())
    return [word for word in stripped_words if word != ""]


def _get_word_to_sitting_count(session: Session) -> dict[str, int]:
    word_to_sitting_count: dict[str, int] = {}
    for office_printed, sitting_count in (
        CRUDOfficePrintedRange(session).get_office_printed_to_sitting_count().items()
    ):
        for word in {word.lower() for word in _get_title_words(office_printed)}:
            word_to_sitting_count[word] = (
                word_to_sitting_count.get(word, 0) + sitting_count
            )
    return word_to_sitting_count


def _is_misread_word(
    word: str, neighbour_words: list[str], word_to_sitting_count: dict[str, int]
) -> bool:
    is_rare = (
        word_to_sitting_count.get(word.lower(), 0) <= _MISREAD_WORD_MAX_SITTING_COUNT
    )
    is_capital_lost = (
        word[0].islower() and word[0].upper() + word[1:] in neighbour_words
    )
    return is_rare or is_capital_lost


def _is_office_printed_misread(
    office_printed: str,
    neighbour_office_printed: str,
    word_to_sitting_count: dict[str, int],
) -> bool:
    neighbour_words = _get_title_words(neighbour_office_printed)
    return any(
        _is_misread_word(word, neighbour_words, word_to_sitting_count)
        for word in _get_title_words(office_printed)
        if word not in neighbour_words
    )


def _get_misread_neighbour_side(
    printed_range_index: int, printed_range_count: int
) -> OfficeMisreadNeighbourSide:
    if printed_range_index == 0:
        return OfficeMisreadNeighbourSide.AFTER
    if printed_range_index == printed_range_count - 1:
        return OfficeMisreadNeighbourSide.BEFORE
    return OfficeMisreadNeighbourSide.BOTH


def _get_office_misread_data(
    printed_range_index: int,
    printed_ranges: list[OfficePrintedRange],
    range_lanes: list[list[OfficeLane]],
    word_to_sitting_count: dict[str, int],
) -> Optional[OfficeMisreadData]:
    printed_range = printed_ranges[printed_range_index]
    if printed_range.sitting_count > _MISREAD_RANGE_MAX_SITTING_COUNT:
        return None
    neighbour_indexes = [
        neighbour_index
        for neighbour_index in (printed_range_index - 1, printed_range_index + 1)
        if 0 <= neighbour_index < len(printed_ranges)
    ]
    if any(
        set(range_lanes[neighbour_index]) != set(range_lanes[printed_range_index])
        for neighbour_index in neighbour_indexes
    ):
        return None
    neighbour_office_printeds = {
        printed_ranges[neighbour_index].office_printed
        for neighbour_index in neighbour_indexes
    }
    if len(neighbour_office_printeds) != 1:
        return None
    neighbour_office_printed = neighbour_office_printeds.pop()
    if not _is_office_printed_misread(
        printed_range.office_printed, neighbour_office_printed, word_to_sitting_count
    ):
        return None
    return OfficeMisreadData(
        neighbour_office_printed=neighbour_office_printed,
        neighbour_side=_get_misread_neighbour_side(
            printed_range_index, len(printed_ranges)
        ),
    )


def _get_minutes_title_print_sitting_date(
    minutes_title_print: _MinutesTitlePrint,
) -> date:
    return minutes_title_print.sitting_date


def _get_membership_id_to_minutes_title_prints(
    membership_ids: list[int], session: Session
) -> dict[int, list[_MinutesTitlePrint]]:
    minutes_attendance_offices = CRUDMinutesAttendanceOffice(
        session
    ).get_all_by_membership_ids(membership_ids)
    minutes_id_to_sitting_date = {
        minutes.id: minutes.sitting_date
        for minutes in CRUDMinutes(session).get_by_ids(
            list(
                {
                    minutes_attendance_office.minutes_id
                    for minutes_attendance_office in minutes_attendance_offices
                }
            )
        )
    }
    membership_id_to_minutes_title_prints: dict[int, list[_MinutesTitlePrint]] = {}
    for minutes_attendance_office in minutes_attendance_offices:
        if minutes_attendance_office.speaker_id is None:
            continue
        membership_id_to_minutes_title_prints.setdefault(
            minutes_attendance_office.speaker_id, []
        ).append(
            _MinutesTitlePrint(
                office_printed=minutes_attendance_office.office_printed,
                sitting_date=minutes_id_to_sitting_date[
                    minutes_attendance_office.minutes_id
                ],
            )
        )
    return {
        membership_id: sorted(
            minutes_title_prints, key=_get_minutes_title_print_sitting_date
        )
        for membership_id, minutes_title_prints in membership_id_to_minutes_title_prints.items()
    }


def _get_office_printeds_with_minutes_titles(
    printed_ranges: list[OfficePrintedRange],
    minutes_title_prints: list[_MinutesTitlePrint],
) -> list[str]:
    return list(
        {printed_range.office_printed for printed_range in printed_ranges}
        | {
            minutes_title_print.office_printed
            for minutes_title_print in minutes_title_prints
        }
    )


def _get_bracketed_qualifiers(office_printed: str) -> set[str]:
    return {
        _WHITESPACE_RUN.sub(_QUALIFIER_SPACE, qualifier.lower()).strip()
        for qualifier in _BRACKETED_QUALIFIER.findall(office_printed)
    }


def _is_minutes_title_different(
    minutes_title: str,
    range_lanes: list[OfficeLane],
    range_qualifiers: set[str],
    office_printed_to_ministries: dict[str, list[MinistryReferenceData]],
) -> bool:
    minutes_title_lanes = get_office_lanes(
        minutes_title,
        [
            ministry.name
            for ministry in office_printed_to_ministries.get(minutes_title, [])
        ],
    )
    return (
        set(minutes_title_lanes) != set(range_lanes)
        or _get_bracketed_qualifiers(minutes_title) != range_qualifiers
    )


def _get_minutes_title_datas(
    printed_range: OfficePrintedRange,
    range_lanes: list[OfficeLane],
    minutes_title_prints: list[_MinutesTitlePrint],
    office_printed_to_ministries: dict[str, list[MinistryReferenceData]],
) -> list[MinutesTitleData]:
    first_sitting_date = printed_range.first_sitting_date.date()
    last_sitting_date = printed_range.last_sitting_date.date()
    minutes_title_to_sitting_dates: dict[str, set[date]] = {}
    for minutes_title_print in minutes_title_prints:
        if first_sitting_date <= minutes_title_print.sitting_date <= last_sitting_date:
            minutes_title_to_sitting_dates.setdefault(
                minutes_title_print.office_printed, set()
            ).add(minutes_title_print.sitting_date)
    range_qualifiers = _get_bracketed_qualifiers(printed_range.office_printed)
    return [
        MinutesTitleData(office_printed=minutes_title, sitting_count=len(sitting_dates))
        for minutes_title, sitting_dates in minutes_title_to_sitting_dates.items()
        if _is_minutes_title_different(
            minutes_title, range_lanes, range_qualifiers, office_printed_to_ministries
        )
    ]


def _get_printed_range_data(
    printed_range: OfficePrintedRange,
    lanes: list[OfficeLane],
    misread: Optional[OfficeMisreadData],
    minutes_titles: list[MinutesTitleData],
    attendance_office_id_to_attendance_office: dict[int, AttendanceOffice],
    office_printed_to_ministries: dict[str, list[MinistryReferenceData]],
    printed_range_id_and_lane_name_to_page_slug: dict[tuple[int, str], str],
) -> PrintedRangeData:
    return PrintedRangeData(
        office_printed=printed_range.office_printed,
        office_class=printed_range.office_class,
        ministries=office_printed_to_ministries.get(printed_range.office_printed, []),
        lanes=[
            OfficeLaneData(
                name=office_lane.name,
                role=office_lane.role,
                slug=printed_range_id_and_lane_name_to_page_slug.get(
                    (printed_range.id, office_lane.name)
                ),
            )
            for office_lane in lanes
        ],
        sitting_count=printed_range.sitting_count,
        first_print=_get_print_evidence_data(
            printed_range.first_sitting_date.date(),
            attendance_office_id_to_attendance_office[
                printed_range.first_attendance_office_id
            ],
        ),
        last_print=_get_print_evidence_data(
            printed_range.last_sitting_date.date(),
            attendance_office_id_to_attendance_office[
                printed_range.last_attendance_office_id
            ],
        ),
        misread=misread,
        minutes_titles=minutes_titles,
    )


def _get_printed_range_datas(
    printed_ranges: list[OfficePrintedRange],
    attendance_office_id_to_attendance_office: dict[int, AttendanceOffice],
    office_printed_to_ministries: dict[str, list[MinistryReferenceData]],
    word_to_sitting_count: dict[str, int],
    minutes_title_prints: list[_MinutesTitlePrint],
    printed_range_id_and_lane_name_to_page_slug: dict[tuple[int, str], str],
) -> list[PrintedRangeData]:
    range_lanes = [
        get_office_lanes(
            printed_range.office_printed,
            [
                ministry.name
                for ministry in office_printed_to_ministries.get(
                    printed_range.office_printed, []
                )
            ],
        )
        for printed_range in printed_ranges
    ]
    return [
        _get_printed_range_data(
            printed_range,
            range_lanes[printed_range_index],
            _get_office_misread_data(
                printed_range_index, printed_ranges, range_lanes, word_to_sitting_count
            ),
            _get_minutes_title_datas(
                printed_range,
                range_lanes[printed_range_index],
                minutes_title_prints,
                office_printed_to_ministries,
            ),
            attendance_office_id_to_attendance_office,
            office_printed_to_ministries,
            printed_range_id_and_lane_name_to_page_slug,
        )
        for printed_range_index, printed_range in enumerate(printed_ranges)
    ]


def _get_latest_office_lane_ranges(
    ministry_page: MinistryPage, latest_sitting_date: date
) -> list[OfficeLaneRange]:
    return [
        office_lane_range
        for part in ministry_page.parts
        for office_lane_range in part.lane_ranges
        if office_lane_range.printed_range.last_sitting_date.date()
        == latest_sitting_date
    ]


def _is_portfolio_role(role: str) -> bool:
    role_without_acting = role.removeprefix(_ACTING_PREFIX)
    return (
        role_without_acting == _COORDINATING_MINISTER_ROLE
        or role_without_acting == _MINISTER_IN_CHARGE_ROLE
    )


def _get_lane_rank(office_lane: OfficeLane) -> _MinistryRank:
    if office_lane.name == _PRIME_MINISTERS_OFFICE_NAME:
        if office_lane.role == _PRIME_MINISTER_ROLE:
            return _MinistryRank.PRIME_MINISTER
        if office_lane.role.endswith(_DEPUTY_PRIME_MINISTER_ROLE_SUFFIX):
            return _MinistryRank.DEPUTY_PRIME_MINISTER
        if office_lane.role == _SENIOR_MINISTER_ROLE:
            return _MinistryRank.SENIOR_MINISTER
    if office_lane.role == _COORDINATING_MINISTER_ROLE:
        return _MinistryRank.COORDINATING_MINISTER
    return _MinistryRank.MINISTER


def _get_membership_id_to_rank(
    latest_office_lane_ranges: list[OfficeLaneRange],
) -> dict[int, _MinistryRank]:
    membership_id_to_rank: dict[int, _MinistryRank] = {}
    for office_lane_range in latest_office_lane_ranges:
        rank = _get_lane_rank(office_lane_range.lane)
        membership_id = office_lane_range.printed_range.speaker_id
        membership_id_to_rank[membership_id] = min(
            rank, membership_id_to_rank.get(membership_id, rank)
        )
    return membership_id_to_rank


def _get_holder_lane_ranges(
    ministry_page: MinistryPage, latest_office_lane_ranges: list[OfficeLaneRange]
) -> list[OfficeLaneRange]:
    if ministry_page.name == _PRIME_MINISTERS_OFFICE_NAME:
        return [
            office_lane_range
            for office_lane_range in latest_office_lane_ranges
            if office_lane_range.lane.role == _PRIME_MINISTER_ROLE
            or office_lane_range.lane.role.endswith(_DEPUTY_PRIME_MINISTER_ROLE_SUFFIX)
        ]
    if ministry_page.kind == MinistryPageKind.PORTFOLIO:
        return [
            office_lane_range
            for office_lane_range in latest_office_lane_ranges
            if _is_portfolio_role(office_lane_range.lane.role)
        ]
    if ministry_page.kind == MinistryPageKind.OFFICE:
        return latest_office_lane_ranges
    minister_lane_ranges = [
        office_lane_range
        for office_lane_range in latest_office_lane_ranges
        if office_lane_range.lane.role == _MINISTER_ROLE
    ]
    if len(minister_lane_ranges) > 0:
        return minister_lane_ranges
    return [
        office_lane_range
        for office_lane_range in latest_office_lane_ranges
        if office_lane_range.lane.role == _ACTING_MINISTER_ROLE
    ]


def _get_index_holder_sort_key(index_holder: _IndexHolder) -> tuple[bool, date, str]:
    return (
        index_holder.role != _PRIME_MINISTER_ROLE,
        index_holder.first_print_date,
        index_holder.name,
    )


def _get_index_holders(
    holder_lane_ranges: list[OfficeLaneRange],
    membership_id_to_person: dict[int, Person],
) -> list[MinistryIndexHolderData]:
    holder_key_to_index_holder: dict[tuple[int, str], _IndexHolder] = {}
    for office_lane_range in holder_lane_ranges:
        person = membership_id_to_person.get(office_lane_range.printed_range.speaker_id)
        if person is None:
            continue
        holder_key = (person.id, office_lane_range.lane.role)
        first_print_date = office_lane_range.printed_range.first_sitting_date.date()
        index_holder = holder_key_to_index_holder.get(holder_key)
        if (
            index_holder is not None
            and index_holder.first_print_date <= first_print_date
        ):
            continue
        holder_key_to_index_holder[holder_key] = _IndexHolder(
            name=person.canonical_name,
            role=office_lane_range.lane.role,
            first_print_date=first_print_date,
        )
    return [
        MinistryIndexHolderData(name=index_holder.name, role=index_holder.role)
        for index_holder in sorted(
            holder_key_to_index_holder.values(), key=_get_index_holder_sort_key
        )
    ]


def _get_ministry_rank(
    holder_lane_ranges: list[OfficeLaneRange],
    membership_id_to_rank: dict[int, _MinistryRank],
) -> _MinistryRank:
    return min(
        (
            membership_id_to_rank[office_lane_range.printed_range.speaker_id]
            for office_lane_range in holder_lane_ranges
        ),
        default=_MinistryRank.MINISTER,
    )


def _get_index_rename_data(
    rename: MinistrySeeAlso, ministry_id_to_ministry: dict[int, Ministry]
) -> MinistryIndexRenameData:
    return MinistryIndexRenameData(
        earlier_name=ministry_id_to_ministry[rename.ministry_id].name,
        later_name=ministry_id_to_ministry[rename.see_also_ministry_id].name,
        effective_date_printed=rename.effective_date_printed,
        source_url=rename.source_url,
    )


def _get_index_entry(
    ministry_page: MinistryPage,
    holders: list[MinistryIndexHolderData],
    is_printed: bool,
    ministry_id_to_ministry: dict[int, Ministry],
    is_ministry_with_questions: bool,
) -> MinistryIndexEntryData:
    printed_ranges = [
        office_lane_range.printed_range
        for part in ministry_page.parts
        for office_lane_range in part.lane_ranges
    ]
    is_leader_of_the_opposition_vacant = (
        ministry_page.name == _LEADER_OF_THE_OPPOSITION_NAME and not is_printed
    )
    return MinistryIndexEntryData(
        slug=ministry_page.slug,
        name=ministry_page.name,
        first_sitting_date=min(
            printed_range.first_sitting_date for printed_range in printed_ranges
        ).date(),
        last_sitting_date=max(
            printed_range.last_sitting_date for printed_range in printed_ranges
        ).date(),
        holders=holders,
        vacant_since=(
            _LEADER_OF_THE_OPPOSITION_VACANT_SINCE_DATE
            if is_leader_of_the_opposition_vacant
            else None
        ),
        renames=[
            _get_index_rename_data(part.renamed_to, ministry_id_to_ministry)
            for part in ministry_page.parts
            if part.renamed_to is not None
        ],
        is_ministry_with_questions=is_ministry_with_questions,
    )


def _get_ranked_entry_sort_key(
    ranked_entry: _RankedMinistryIndexEntry,
) -> tuple[bool, _MinistryRank, str]:
    return (
        ranked_entry.entry.name != _PRIME_MINISTERS_OFFICE_NAME,
        ranked_entry.rank,
        ranked_entry.entry.name,
    )


def _get_office_entry_sort_key(entry: MinistryIndexEntryData) -> tuple[int, str]:
    for position, office_name in enumerate(_STRUCTURE_MENU_OFFICE_NAMES):
        if entry.name == office_name:
            return (position, entry.name)
    return (len(_STRUCTURE_MENU_OFFICE_NAMES), entry.name)


def _get_former_entry_sort_key(entry: MinistryIndexEntryData) -> tuple[date, str]:
    return (entry.first_sitting_date, entry.name)


def _get_uncached_all_ministries(session: Session) -> GetAllMinistriesResponse:
    ministry_page_reading = get_ministry_page_reading(session)
    latest_sitting_date = ministry_page_reading.latest_sitting_date
    slug_to_latest_office_lane_ranges = {
        ministry_page.slug: _get_latest_office_lane_ranges(
            ministry_page, latest_sitting_date
        )
        for ministry_page in ministry_page_reading.ministry_pages
    }
    slug_to_holder_lane_ranges = {
        ministry_page.slug: _get_holder_lane_ranges(
            ministry_page, slug_to_latest_office_lane_ranges[ministry_page.slug]
        )
        for ministry_page in ministry_page_reading.ministry_pages
    }
    all_holder_lane_ranges = [
        office_lane_range
        for holder_lane_ranges in slug_to_holder_lane_ranges.values()
        for office_lane_range in holder_lane_ranges
    ]
    membership_id_to_person = get_membership_id_to_person(
        list(
            {
                office_lane_range.printed_range.speaker_id
                for office_lane_range in all_holder_lane_ranges
            }
        ),
        session,
    )
    membership_id_to_rank = _get_membership_id_to_rank(
        [
            office_lane_range
            for latest_office_lane_ranges in slug_to_latest_office_lane_ranges.values()
            for office_lane_range in latest_office_lane_ranges
        ]
    )
    ministry_ids_with_questions = set(
        CRUDReport(session).get_all_ministry_ids_by_report_put_to_excluding_report_ids(
            get_taken_down_report_ids(session)
        )
    )
    ranked_ministries: list[_RankedMinistryIndexEntry] = []
    ranked_portfolios: list[_RankedMinistryIndexEntry] = []
    offices: list[MinistryIndexEntryData] = []
    former_ministries: list[MinistryIndexEntryData] = []
    former_offices: list[MinistryIndexEntryData] = []
    for ministry_page in ministry_page_reading.ministry_pages:
        is_printed = is_ministry_page_printed_at(ministry_page, latest_sitting_date)
        holder_lane_ranges = slug_to_holder_lane_ranges[ministry_page.slug]
        entry = _get_index_entry(
            ministry_page,
            _get_index_holders(holder_lane_ranges, membership_id_to_person),
            is_printed,
            ministry_page_reading.ministry_id_to_ministry,
            ministry_page.kind == MinistryPageKind.MINISTRY
            and any(
                ministry_id in ministry_ids_with_questions
                for ministry_id in get_ministry_page_ministry_ids(
                    ministry_page_reading, ministry_page
                )
            ),
        )
        if ministry_page.kind == MinistryPageKind.OFFICE:
            if is_printed or ministry_page.name == _LEADER_OF_THE_OPPOSITION_NAME:
                offices.append(entry)
                continue
            former_offices.append(entry)
            continue
        if not is_printed:
            former_ministries.append(entry)
            continue
        ranked_entry = _RankedMinistryIndexEntry(
            rank=_get_ministry_rank(holder_lane_ranges, membership_id_to_rank),
            entry=entry,
        )
        if ministry_page.kind == MinistryPageKind.PORTFOLIO:
            ranked_portfolios.append(ranked_entry)
            continue
        ranked_ministries.append(ranked_entry)
    return GetAllMinistriesResponse(
        ministries=[
            ranked_entry.entry
            for ranked_entry in sorted(
                ranked_ministries, key=_get_ranked_entry_sort_key
            )
        ],
        portfolios=[
            ranked_entry.entry
            for ranked_entry in sorted(
                ranked_portfolios, key=_get_ranked_entry_sort_key
            )
        ],
        offices=sorted(offices, key=_get_office_entry_sort_key),
        former_ministries=sorted(former_ministries, key=_get_former_entry_sort_key),
        former_offices=sorted(former_offices, key=_get_former_entry_sort_key),
    )


def _get_rename_data(
    rename: MinistrySeeAlso, ministry_id_to_ministry: dict[int, Ministry]
) -> MinistryRenameData:
    return MinistryRenameData(
        name=ministry_id_to_ministry[rename.see_also_ministry_id].name,
        effective_date_printed=rename.effective_date_printed,
        source_title=rename.source_title,
        source_url=rename.source_url,
    )


def _get_printed_name_data(
    part: MinistryPagePart, ministry_id_to_ministry: dict[int, Ministry]
) -> MinistryPrintedNameData:
    printed_ranges = [
        office_lane_range.printed_range for office_lane_range in part.lane_ranges
    ]
    return MinistryPrintedNameData(
        name=part.name,
        first_sitting_date=min(
            printed_range.first_sitting_date for printed_range in printed_ranges
        ).date(),
        last_sitting_date=max(
            printed_range.last_sitting_date for printed_range in printed_ranges
        ).date(),
        renamed_to=(
            None
            if part.renamed_to is None
            else _get_rename_data(part.renamed_to, ministry_id_to_ministry)
        ),
    )


def _get_ministry_page_slug_by_name_and_date(
    ministry_page_reading: MinistryPageReading, name: str, effective_date: date
) -> Optional[str]:
    try:
        return get_ministry_page_by_name_and_date(
            ministry_page_reading, name, effective_date
        ).slug
    except OfficeMinistryNotFoundException:
        return None


def _get_see_also_effective_date(ministry_see_also: MinistrySeeAlso) -> date:
    return get_effective_date(ministry_see_also.effective_date_printed)


def _get_see_also_data(
    ministry_page_reading: MinistryPageReading,
    direction: MinistrySeeAlsoDirection,
    other_ministry: Ministry,
    ministry_see_also: MinistrySeeAlso,
) -> MinistrySeeAlsoData:
    return MinistrySeeAlsoData(
        direction=direction,
        slug=get_ministry_page_by_name_and_date(
            ministry_page_reading,
            other_ministry.name,
            _get_see_also_effective_date(ministry_see_also),
        ).slug,
        name=other_ministry.name,
        effective_date_printed=ministry_see_also.effective_date_printed,
        source_url=ministry_see_also.source_url,
    )


def _get_see_also_datas(
    ministry_page_reading: MinistryPageReading, ministry_page: MinistryPage
) -> list[MinistrySeeAlsoData]:
    see_also_datas: list[MinistrySeeAlsoData] = []
    formed_from_see_alsos = sorted(
        (
            ministry_see_also
            for ministry_see_also in ministry_page_reading.ministry_see_alsos
            if ministry_see_also.kind == MinistrySeeAlsoKind.FORMED_FROM
        ),
        key=_get_see_also_effective_date,
    )
    for ministry_see_also in formed_from_see_alsos:
        from_ministry = ministry_page_reading.ministry_id_to_ministry[
            ministry_see_also.ministry_id
        ]
        to_ministry = ministry_page_reading.ministry_id_to_ministry[
            ministry_see_also.see_also_ministry_id
        ]
        effective_date = _get_see_also_effective_date(ministry_see_also)
        is_from_on_page = (
            _get_ministry_page_slug_by_name_and_date(
                ministry_page_reading, from_ministry.name, effective_date
            )
            == ministry_page.slug
        )
        is_to_on_page = (
            _get_ministry_page_slug_by_name_and_date(
                ministry_page_reading, to_ministry.name, effective_date
            )
            == ministry_page.slug
        )
        if is_from_on_page and is_to_on_page:
            continue
        if is_from_on_page:
            see_also_datas.append(
                _get_see_also_data(
                    ministry_page_reading,
                    MinistrySeeAlsoDirection.TO_OTHER,
                    to_ministry,
                    ministry_see_also,
                )
            )
            continue
        if is_to_on_page:
            see_also_datas.append(
                _get_see_also_data(
                    ministry_page_reading,
                    MinistrySeeAlsoDirection.FROM_OTHER,
                    from_ministry,
                    ministry_see_also,
                )
            )
    return see_also_datas


def _is_office_lane_data_on_page(
    office_lane_data: OfficeLaneData, page_office_lanes: list[OfficeLane]
) -> bool:
    return any(
        page_office_lane.name == office_lane_data.name
        and page_office_lane.role == office_lane_data.role
        for page_office_lane in page_office_lanes
    )


def _get_page_printed_range_data(
    printed_range_data: PrintedRangeData, page_office_lanes: list[OfficeLane]
) -> PrintedRangeData:
    return PrintedRangeData(
        office_printed=printed_range_data.office_printed,
        office_class=printed_range_data.office_class,
        ministries=printed_range_data.ministries,
        lanes=[
            office_lane_data
            for office_lane_data in printed_range_data.lanes
            if _is_office_lane_data_on_page(office_lane_data, page_office_lanes)
        ],
        sitting_count=printed_range_data.sitting_count,
        first_print=printed_range_data.first_print,
        last_print=printed_range_data.last_print,
        misread=printed_range_data.misread,
        minutes_titles=printed_range_data.minutes_titles,
    )


def _get_membership_parliament_number(membership: Speaker) -> int:
    return membership.parliament_number


def _get_page_membership_datas(
    page_lane_ranges: list[OfficeLaneRange], session: Session
) -> list[PersonPrintedRangesMembershipData]:
    membership_ids = list(
        {
            office_lane_range.printed_range.speaker_id
            for office_lane_range in page_lane_ranges
        }
    )
    printed_range_id_to_page_office_lanes: dict[int, list[OfficeLane]] = {}
    for office_lane_range in page_lane_ranges:
        printed_range_id_to_page_office_lanes.setdefault(
            office_lane_range.printed_range.id, []
        ).append(office_lane_range.lane)
    printed_ranges = CRUDOfficePrintedRange(session).get_all_by_membership_ids(
        membership_ids
    )
    attendance_office_id_to_attendance_office = (
        _get_attendance_office_id_to_attendance_office(printed_ranges, session)
    )
    membership_id_to_minutes_title_prints = _get_membership_id_to_minutes_title_prints(
        membership_ids, session
    )
    office_printed_to_ministries = _get_office_printed_to_ministries(
        _get_office_printeds_with_minutes_titles(
            printed_ranges,
            [
                minutes_title_print
                for minutes_title_prints in membership_id_to_minutes_title_prints.values()
                for minutes_title_print in minutes_title_prints
            ],
        ),
        session,
    )
    word_to_sitting_count = _get_word_to_sitting_count(session)
    membership_id_to_printed_ranges: dict[int, list[OfficePrintedRange]] = {}
    for printed_range in printed_ranges:
        membership_id_to_printed_ranges.setdefault(printed_range.speaker_id, []).append(
            printed_range
        )
    printed_range_id_and_lane_name_to_page_slug = get_ministry_page_reading(
        session
    ).printed_range_id_and_lane_name_to_page_slug
    membership_datas: list[PersonPrintedRangesMembershipData] = []
    for membership in sorted(
        CRUDMembership(session).get_by_ids(membership_ids),
        key=_get_membership_parliament_number,
    ):
        membership_printed_ranges = membership_id_to_printed_ranges[membership.id]
        printed_range_datas = _get_printed_range_datas(
            membership_printed_ranges,
            attendance_office_id_to_attendance_office,
            office_printed_to_ministries,
            word_to_sitting_count,
            membership_id_to_minutes_title_prints.get(membership.id, []),
            printed_range_id_and_lane_name_to_page_slug,
        )
        page_printed_range_datas = [
            _get_page_printed_range_data(
                printed_range_data,
                printed_range_id_to_page_office_lanes[printed_range.id],
            )
            for printed_range, printed_range_data in zip(
                membership_printed_ranges, printed_range_datas
            )
            if printed_range.id in printed_range_id_to_page_office_lanes
        ]
        membership_datas.extend(
            membership_data
            for membership_data in _get_person_printed_ranges_membership_datas(
                membership, page_printed_range_datas, [], session
            )
            if len(membership_data.ranges) > 0
        )
    return membership_datas


def _get_ministry_page_holder_datas(
    ministry_page: MinistryPage, session: Session
) -> list[MinistryPageHolderData]:
    page_lane_ranges = [
        office_lane_range
        for part in ministry_page.parts
        for office_lane_range in part.lane_ranges
    ]
    membership_id_to_person = get_membership_id_to_person(
        list(
            {
                office_lane_range.printed_range.speaker_id
                for office_lane_range in page_lane_ranges
            }
        ),
        session,
    )
    person_id_to_first_print_date: dict[int, date] = {}
    for office_lane_range in page_lane_ranges:
        person = membership_id_to_person.get(office_lane_range.printed_range.speaker_id)
        if person is None:
            continue
        first_print_date = office_lane_range.printed_range.first_sitting_date.date()
        person_id_to_first_print_date[person.id] = min(
            first_print_date,
            person_id_to_first_print_date.get(person.id, first_print_date),
        )
    person_id_to_membership_datas: dict[
        int, list[PersonPrintedRangesMembershipData]
    ] = {}
    for membership_data in _get_page_membership_datas(page_lane_ranges, session):
        person = membership_id_to_person.get(membership_data.membership_id)
        if person is None:
            continue
        person_id_to_membership_datas.setdefault(person.id, []).append(membership_data)
    person_id_to_person = {
        person.id: person for person in membership_id_to_person.values()
    }
    return [
        MinistryPageHolderData(
            person_id=person_id,
            person_slug=get_person_slug(person_id_to_person[person_id].canonical_name),
            name=person_id_to_person[person_id].canonical_name,
            memberships=person_id_to_membership_datas[person_id],
        )
        for _, _, person_id in sorted(
            (
                person_id_to_first_print_date[person_id],
                person_id_to_person[person_id].canonical_name,
                person_id,
            )
            for person_id in person_id_to_membership_datas
        )
    ]


def _get_uncached_ministry(
    ministry_page: MinistryPage,
    ministry_page_reading: MinistryPageReading,
    session: Session,
) -> GetMinistryResponse:
    return GetMinistryResponse(
        slug=ministry_page.slug,
        name=ministry_page.name,
        is_former=(
            ministry_page.kind != MinistryPageKind.OFFICE
            and not is_ministry_page_printed_at(
                ministry_page, ministry_page_reading.latest_sitting_date
            )
        ),
        names=[
            _get_printed_name_data(part, ministry_page_reading.ministry_id_to_ministry)
            for part in ministry_page.parts
            if len(part.lane_ranges) > 0
        ],
        see_also=_get_see_also_datas(ministry_page_reading, ministry_page),
        holders=_get_ministry_page_holder_datas(ministry_page, session),
    )


def fill_ministry_caches(session: Session) -> None:
    global _cached_ministry_slug_to_ministry_response, _cached_all_ministries
    fill_ministry_page_reading_cache(session)
    ministry_page_reading = get_ministry_page_reading(session)
    _cached_ministry_slug_to_ministry_response = {
        ministry_page.slug: _get_uncached_ministry(
            ministry_page, ministry_page_reading, session
        )
        for ministry_page in ministry_page_reading.ministry_pages
    }
    _cached_all_ministries = _get_uncached_all_ministries(session)


def get_all_ministries(session: Session) -> GetAllMinistriesResponse:
    global _cached_all_ministries
    cached_all_ministries = _cached_all_ministries
    if cached_all_ministries is not None:
        return cached_all_ministries
    uncached_all_ministries = _get_uncached_all_ministries(session)
    _cached_all_ministries = uncached_all_ministries
    return uncached_all_ministries


def get_ministry(ministry_slug: str, session: Session) -> GetMinistryResponse:
    ministry_page_reading = get_ministry_page_reading(session)
    ministry_page = get_ministry_page_by_slug(ministry_page_reading, ministry_slug)
    cached_ministry_response = _cached_ministry_slug_to_ministry_response.get(
        ministry_page.slug
    )
    if cached_ministry_response is not None:
        return cached_ministry_response
    return _get_uncached_ministry(ministry_page, ministry_page_reading, session)


def get_ministry_questions(
    ministry_id: int,
    relation: MinistryQuestionRelation,
    page: int,
    page_size: int,
    session: Session,
) -> GetMinistryQuestionsResponse:
    ministry = _get_validated_ministry(ministry_id, session)
    excluded_report_ids = get_taken_down_report_ids(session)
    report_ids = _get_ministry_report_ids(
        ministry.id,
        relation,
        excluded_report_ids,
        page_size,
        (page - 1) * page_size,
        session,
    )
    report_id_to_report = {
        report.id: report for report in CRUDReport(session).get_by_ids(report_ids)
    }
    reports = [report_id_to_report[report_id] for report_id in report_ids]
    put_tos = CRUDReportPutTo(session).get_all_by_sprs_report_ids(
        [report.report_id for report in reports]
    )
    participants = CRUDReportParticipant(session).get_all_by_report_ids_and_role(
        report_ids, ParticipantRole.ANSWERER
    )
    office_printed_to_ministries = _get_office_printed_to_ministries(
        _get_put_to_and_answered_by_office_printeds(put_tos, participants), session
    )
    sprs_report_id_to_put_tos: dict[str, list[ReportPutTo]] = {}
    for put_to in put_tos:
        sprs_report_id_to_put_tos.setdefault(put_to.sprs_report_id, []).append(put_to)
    report_id_to_participants: dict[int, list[ReportParticipant]] = {}
    for participant in participants:
        report_id_to_participants.setdefault(participant.report_id, []).append(
            participant
        )
    return GetMinistryQuestionsResponse(
        total_count=_get_ministry_report_count(
            ministry.id, relation, excluded_report_ids, session
        ),
        questions=[
            MinistryQuestionData(
                report_slug=get_report_slug(report.report_id),
                title=report.title,
                sitting_date=report.sitting_date.date(),
                report_type=report.report_type,
                put_to=_get_put_to_data(
                    sprs_report_id_to_put_tos.get(report.report_id, []),
                    office_printed_to_ministries,
                ),
                answered_by=_get_answered_by_data(
                    report_id_to_participants.get(report.id, []),
                    office_printed_to_ministries,
                ),
            )
            for report in reports
        ],
    )


def get_membership_printed_ranges(
    membership_id: int, session: Session
) -> GetMembershipPrintedRangesResponse:
    membership = _get_validated_membership(membership_id, session)
    printed_ranges = CRUDOfficePrintedRange(session).get_all_by_membership_id(
        membership.id
    )
    attendance_office_id_to_attendance_office = (
        _get_attendance_office_id_to_attendance_office(printed_ranges, session)
    )
    minutes_title_prints = _get_membership_id_to_minutes_title_prints(
        [membership.id], session
    ).get(membership.id, [])
    office_printed_to_ministries = _get_office_printed_to_ministries(
        _get_office_printeds_with_minutes_titles(printed_ranges, minutes_title_prints),
        session,
    )
    return GetMembershipPrintedRangesResponse(
        membership_id=membership.id,
        ranges=_get_printed_range_datas(
            printed_ranges,
            attendance_office_id_to_attendance_office,
            office_printed_to_ministries,
            _get_word_to_sitting_count(session),
            minutes_title_prints,
            get_ministry_page_reading(
                session
            ).printed_range_id_and_lane_name_to_page_slug,
        ),
    )


@dataclass(frozen=True)
class _PrintedRangePeriod:
    parliament_number: int
    legislative_assembly_election_year: Optional[int]
    first_sitting_date: date
    last_sitting_date: Optional[date]
    is_continued_into_parliament_1: bool


def _is_sitting_date_in_period(
    sitting_date: date,
    period_first_sitting_date: date,
    period_last_sitting_date: Optional[date],
) -> bool:
    if sitting_date < period_first_sitting_date:
        return False
    if period_last_sitting_date is None:
        return True
    return sitting_date <= period_last_sitting_date


def _get_period_printed_range_data(
    printed_range_data: PrintedRangeData,
    sitting_date_to_attendance_office: dict[date, AttendanceOffice],
    period_first_sitting_date: date,
    period_last_sitting_date: Optional[date],
) -> Optional[PrintedRangeData]:
    sitting_dates = sorted(
        sitting_date
        for sitting_date in sitting_date_to_attendance_office
        if _is_sitting_date_in_period(
            sitting_date, period_first_sitting_date, period_last_sitting_date
        )
    )
    if not sitting_dates:
        return None
    is_first_print_in_period = _is_sitting_date_in_period(
        printed_range_data.first_print.sitting_date,
        period_first_sitting_date,
        period_last_sitting_date,
    )
    is_last_print_in_period = _is_sitting_date_in_period(
        printed_range_data.last_print.sitting_date,
        period_first_sitting_date,
        period_last_sitting_date,
    )
    return PrintedRangeData(
        office_printed=printed_range_data.office_printed,
        office_class=printed_range_data.office_class,
        ministries=printed_range_data.ministries,
        lanes=printed_range_data.lanes,
        sitting_count=len(sitting_dates),
        first_print=(
            printed_range_data.first_print
            if is_first_print_in_period
            else _get_print_evidence_data(
                sitting_dates[0], sitting_date_to_attendance_office[sitting_dates[0]]
            )
        ),
        last_print=(
            printed_range_data.last_print
            if is_last_print_in_period
            else _get_print_evidence_data(
                sitting_dates[-1], sitting_date_to_attendance_office[sitting_dates[-1]]
            )
        ),
        misread=printed_range_data.misread,
        minutes_titles=printed_range_data.minutes_titles,
    )


def _get_whole_printed_range_period(membership: Speaker) -> _PrintedRangePeriod:
    return _PrintedRangePeriod(
        parliament_number=membership.parliament_number,
        legislative_assembly_election_year=None,
        first_sitting_date=date.min,
        last_sitting_date=None,
        is_continued_into_parliament_1=False,
    )


def _get_first_parliament_printed_range_period(
    membership: Speaker,
) -> _PrintedRangePeriod:
    return _PrintedRangePeriod(
        parliament_number=membership.parliament_number,
        legislative_assembly_election_year=None,
        first_sitting_date=_FIRST_PARLIAMENT_FIRST_SITTING_DATE,
        last_sitting_date=None,
        is_continued_into_parliament_1=False,
    )


def _get_assembly_term_printed_range_periods(
    legislative_assemblies: list[LegislativeAssembly],
    is_continued_into_parliament_1: bool,
) -> list[_PrintedRangePeriod]:
    return [
        _PrintedRangePeriod(
            parliament_number=_LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
            legislative_assembly_election_year=legislative_assembly.election_year,
            first_sitting_date=legislative_assembly.first_sitting_date,
            last_sitting_date=legislative_assembly.last_sitting_date,
            is_continued_into_parliament_1=is_continued_into_parliament_1,
        )
        for legislative_assembly in legislative_assemblies
    ]


def _get_printed_range_periods(
    membership: Speaker, legislative_assemblies: list[LegislativeAssembly]
) -> list[_PrintedRangePeriod]:
    if membership.parliament_number == _FIRST_PARLIAMENT_NUMBER:
        if not legislative_assemblies:
            return [
                _get_first_parliament_printed_range_period(membership),
                _PrintedRangePeriod(
                    parliament_number=_LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
                    legislative_assembly_election_year=None,
                    first_sitting_date=date.min,
                    last_sitting_date=_FIRST_PARLIAMENT_FIRST_SITTING_DATE - ONE_DAY,
                    is_continued_into_parliament_1=True,
                ),
            ]
        return [
            _get_first_parliament_printed_range_period(membership),
            *_get_assembly_term_printed_range_periods(legislative_assemblies, True),
        ]
    if not legislative_assemblies:
        return [_get_whole_printed_range_period(membership)]
    if membership.parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER:
        return _get_assembly_term_printed_range_periods(legislative_assemblies, False)
    return [_get_whole_printed_range_period(membership)]


def _get_validated_printed_range_period(
    sitting_date: date, periods: list[_PrintedRangePeriod]
) -> _PrintedRangePeriod:
    for period in periods:
        if _is_sitting_date_in_period(
            sitting_date, period.first_sitting_date, period.last_sitting_date
        ):
            return period
    raise LegislativeAssemblySittingOutsideTermsException


def _get_person_printed_ranges_membership_datas(
    membership: Speaker,
    printed_range_datas: list[PrintedRangeData],
    legislative_assemblies: list[LegislativeAssembly],
    session: Session,
) -> list[PersonPrintedRangesMembershipData]:
    periods = _get_printed_range_periods(membership, legislative_assemblies)
    period_to_printed_range_datas: dict[_PrintedRangePeriod, list[PrintedRangeData]] = {
        period: [] for period in periods
    }
    for printed_range_data in printed_range_datas:
        first_period = _get_validated_printed_range_period(
            printed_range_data.first_print.sitting_date, periods
        )
        last_period = _get_validated_printed_range_period(
            printed_range_data.last_print.sitting_date, periods
        )
        if first_period == last_period:
            period_to_printed_range_datas[first_period].append(printed_range_data)
            continue
        sitting_date_to_attendance_office = CRUDAttendanceOffice(
            session
        ).get_sitting_date_to_attendance_office_by_membership_id_and_office_printed_and_sitting_date_from_and_sitting_date_to(
            membership.id,
            printed_range_data.office_printed,
            printed_range_data.first_print.sitting_date,
            printed_range_data.last_print.sitting_date,
        )
        for period in periods:
            period_printed_range_data = _get_period_printed_range_data(
                printed_range_data,
                sitting_date_to_attendance_office,
                period.first_sitting_date,
                period.last_sitting_date,
            )
            if period_printed_range_data is not None:
                period_to_printed_range_datas[period].append(period_printed_range_data)
    membership_datas = [
        PersonPrintedRangesMembershipData(
            membership_id=membership.id,
            parliament_number=period.parliament_number,
            legislative_assembly_election_year=period.legislative_assembly_election_year,
            is_continued_into_parliament_1=period.is_continued_into_parliament_1,
            ranges=period_printed_range_datas,
        )
        for period, period_printed_range_datas in period_to_printed_range_datas.items()
        if len(period_printed_range_datas) > 0
        or period.parliament_number == _FIRST_PARLIAMENT_NUMBER
    ]
    if not membership_datas:
        return [
            PersonPrintedRangesMembershipData(
                membership_id=membership.id,
                parliament_number=membership.parliament_number,
                legislative_assembly_election_year=None,
                is_continued_into_parliament_1=False,
                ranges=[],
            )
        ]
    return membership_datas


def get_person_printed_ranges(
    person_id: int, session: Session
) -> GetPersonPrintedRangesResponse:
    person = _get_validated_person(person_id, session)
    memberships = CRUDMembership(session).get_all_by_person_id(person.id)
    printed_ranges = CRUDOfficePrintedRange(session).get_all_by_membership_ids(
        [membership.id for membership in memberships]
    )
    attendance_office_id_to_attendance_office = (
        _get_attendance_office_id_to_attendance_office(printed_ranges, session)
    )
    membership_id_to_minutes_title_prints = _get_membership_id_to_minutes_title_prints(
        [membership.id for membership in memberships], session
    )
    office_printed_to_ministries = _get_office_printed_to_ministries(
        _get_office_printeds_with_minutes_titles(
            printed_ranges,
            [
                minutes_title_print
                for minutes_title_prints in membership_id_to_minutes_title_prints.values()
                for minutes_title_print in minutes_title_prints
            ],
        ),
        session,
    )
    word_to_sitting_count = _get_word_to_sitting_count(session)
    printed_range_id_and_lane_name_to_page_slug = get_ministry_page_reading(
        session
    ).printed_range_id_and_lane_name_to_page_slug
    membership_id_to_printed_ranges: dict[int, list[OfficePrintedRange]] = {}
    for printed_range in printed_ranges:
        membership_id_to_printed_ranges.setdefault(printed_range.speaker_id, []).append(
            printed_range
        )
    legislative_assemblies = CRUDLegislativeAssembly(session).get_all()
    return GetPersonPrintedRangesResponse(
        person_id=person.id,
        memberships=[
            membership_data
            for membership in memberships
            for membership_data in _get_person_printed_ranges_membership_datas(
                membership,
                _get_printed_range_datas(
                    membership_id_to_printed_ranges.get(membership.id, []),
                    attendance_office_id_to_attendance_office,
                    office_printed_to_ministries,
                    word_to_sitting_count,
                    membership_id_to_minutes_title_prints.get(membership.id, []),
                    printed_range_id_and_lane_name_to_page_slug,
                ),
                legislative_assemblies,
                session,
            )
        ],
    )


def get_report_offices(report_slug: str, session: Session) -> GetReportOfficesResponse:
    report = _get_validated_report(report_slug, session)
    put_tos = CRUDReportPutTo(session).get_all_by_sprs_report_id(report.report_id)
    participants = CRUDReportParticipant(session).get_all_by_report_id_and_role(
        report.id, ParticipantRole.ANSWERER
    )
    office_printed_to_ministries = _get_office_printed_to_ministries(
        _get_put_to_and_answered_by_office_printeds(put_tos, participants), session
    )
    return GetReportOfficesResponse(
        put_to=_get_put_to_data(put_tos, office_printed_to_ministries),
        answered_by=_get_answered_by_data(participants, office_printed_to_ministries),
    )
