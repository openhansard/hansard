from dataclasses import dataclass
from datetime import date
from itertools import groupby, pairwise
from typing import Optional

from sqlmodel import Session

from crud.attendance import CRUDAttendance
from crud.membership import CRUDMembership
from crud.minutes import CRUDMinutes
from crud.minutes_recorded_dissent import CRUDMinutesRecordedDissent
from crud.party_affiliation import CRUDPartyAffiliation
from crud.recorded_dissent import CRUDRecordedDissent
from crud.recorded_dissent_member import CRUDRecordedDissentMember
from crud.report import CRUDReport
from crud.speech import CRUDSpeech
from database.minutes import Minutes
from database.minutes_recorded_dissent import MinutesRecordedDissent
from database.party_affiliation import PartyAffiliation
from database.person import Person
from database.recorded_dissent import RecordedDissent
from database.recorded_dissent_member import RecordedDissentMember
from database.report import Report
from database.speaker import Speaker
from enums import (
    DissentDecision,
    RecordedDissentChoice,
    RecordedDissentSource,
    ReportType,
)
from middleware.membership import get_membership_id_to_person
from middleware.takedown import is_report_slug_taken_down
from schemas.dissent import (
    DissentData,
    DissentMemberData,
    DissentMinutesData,
    GetAllDissentsResponse,
)
from utils.dissent_label import (
    DISSENT_RESULT_LINE_PATTERN,
    get_dissent_decision,
    get_dissent_label,
    get_shared_row_label,
)
from utils.party_on_date import get_party_on_date
from utils.person_slug import get_person_slug
from utils.report_slug import get_report_slug
from utils.sitting_date import get_sitting_date_text


@dataclass(frozen=True)
class _DissentList:
    recorded_dissent: RecordedDissent
    minutes_recorded_dissent: Optional[MinutesRecordedDissent]
    members: tuple[RecordedDissentMember, ...]
    result_line: Optional[str]


@dataclass(frozen=True)
class _DissentQuestion:
    dissent_lists: tuple[_DissentList, ...]
    label: str
    decision: Optional[DissentDecision]


@dataclass(frozen=True)
class _MemberLookup:
    membership_id_to_membership: dict[int, Speaker]
    membership_id_to_person: dict[int, Person]
    membership_id_to_party_affiliations: dict[int, list[PartyAffiliation]]
    sitting_date_and_membership_id_to_location_name: dict[tuple[str, int], str]


def _get_member_key(member: RecordedDissentMember) -> int | str:
    return member.printed_name if member.speaker_id is None else member.speaker_id


# NOTE: the names Hansard prints come first, as on a counted vote, and the minutes add a member whom Hansard leaves out, such as Ms Sylvia Lim on 18 October 2010
def _get_members_of_both_lists(
    members: list[RecordedDissentMember],
) -> tuple[RecordedDissentMember, ...]:
    member_key_to_member: dict[int | str, RecordedDissentMember] = {}
    for list_source in (RecordedDissentSource.HANSARD, RecordedDissentSource.MINUTES):
        for member in members:
            if member.list_source == list_source:
                member_key_to_member.setdefault(_get_member_key(member), member)
    return tuple(member_key_to_member.values())


def _get_recorded_dissent_id_to_result_line(
    recorded_dissents: list[RecordedDissent],
    report_id_to_report: dict[str, Report],
    session: Session,
) -> dict[int, str]:
    result_speeches = CRUDSpeech(
        session
    ).get_all_by_report_ids_with_transcript_matching(
        sorted(report.id for report in report_id_to_report.values()),
        DISSENT_RESULT_LINE_PATTERN,
    )
    recorded_dissent_id_to_result_line: dict[int, str] = {}
    for recorded_dissent in recorded_dissents:
        if (
            recorded_dissent.sprs_report_id is None
            or recorded_dissent.speech_ordinal is None
        ):
            continue
        # NOTE: a result line belongs to the last dissent before it, so the search stops at the report's next dissent
        later_ordinals = [
            other.speech_ordinal
            for other in recorded_dissents
            if other.sprs_report_id == recorded_dissent.sprs_report_id
            and other.speech_ordinal is not None
            and other.speech_ordinal > recorded_dissent.speech_ordinal
        ]
        result_lines = [
            speech.transcript
            for speech in result_speeches
            if speech.report_id
            == report_id_to_report[recorded_dissent.sprs_report_id].id
            and speech.ordinal > recorded_dissent.speech_ordinal
            and (not later_ordinals or speech.ordinal < min(later_ordinals))
        ]
        if result_lines:
            recorded_dissent_id_to_result_line[recorded_dissent.id] = result_lines[0]
    return recorded_dissent_id_to_result_line


def _get_dissent_lists(
    recorded_dissents: list[RecordedDissent],
    report_id_to_report: dict[str, Report],
    session: Session,
) -> list[_DissentList]:
    recorded_dissent_id_to_minutes_recorded_dissent = {
        minutes_recorded_dissent.recorded_dissent_id: minutes_recorded_dissent
        for minutes_recorded_dissent in CRUDMinutesRecordedDissent(session).get_all()
    }
    recorded_dissent_id_to_members: dict[int, list[RecordedDissentMember]] = {}
    for member in CRUDRecordedDissentMember(session).get_all():
        recorded_dissent_id_to_members.setdefault(
            member.recorded_dissent_id, []
        ).append(member)
    recorded_dissent_id_to_result_line = _get_recorded_dissent_id_to_result_line(
        recorded_dissents, report_id_to_report, session
    )
    return [
        _DissentList(
            recorded_dissent=recorded_dissent,
            minutes_recorded_dissent=recorded_dissent_id_to_minutes_recorded_dissent.get(
                recorded_dissent.id
            ),
            members=_get_members_of_both_lists(
                recorded_dissent_id_to_members.get(recorded_dissent.id, [])
            ),
            result_line=recorded_dissent_id_to_result_line.get(recorded_dissent.id),
        )
        for recorded_dissent in recorded_dissents
    ]


def _get_minutes_ordinal(dissent_list: _DissentList) -> int:
    if dissent_list.minutes_recorded_dissent is None:
        return 0
    return dissent_list.minutes_recorded_dissent.ordinal


def _get_speech_ordinal(dissent_list: _DissentList) -> int:
    return dissent_list.recorded_dissent.speech_ordinal or 0


# NOTE: the minutes number every list they print, and a list only one of the two sources holds has no number in the other, so a debate follows the source that holds all of its lists
def _get_dissent_lists_in_order(
    dissent_lists: list[_DissentList],
) -> list[_DissentList]:
    if all(
        dissent_list.minutes_recorded_dissent is not None
        for dissent_list in dissent_lists
    ):
        return sorted(dissent_lists, key=_get_minutes_ordinal)
    return sorted(dissent_lists, key=_get_speech_ordinal)


# NOTE: the minutes print the dissents and the abstentions on one question as one list, which is stored once for each choice
def _is_same_question(first: _DissentList, second: _DissentList) -> bool:
    if (
        first.minutes_recorded_dissent is None
        or second.minutes_recorded_dissent is None
    ):
        return False
    return (
        first.minutes_recorded_dissent.printed_list
        == second.minutes_recorded_dissent.printed_list
        and first.minutes_recorded_dissent.ordinal + 1
        == second.minutes_recorded_dissent.ordinal
        and first.recorded_dissent.choice != second.recorded_dissent.choice
    )


def _get_question_texts(dissent_list: _DissentList) -> list[str]:
    minutes_recorded_dissent = dissent_list.minutes_recorded_dissent
    texts = [dissent_list.recorded_dissent.question_text]
    if minutes_recorded_dissent is not None:
        texts = [
            minutes_recorded_dissent.question_text,
            minutes_recorded_dissent.printed_decision,
            *texts,
        ]
    return [text for text in texts if text is not None]


def _get_decision_texts(dissent_list: _DissentList) -> list[str]:
    minutes_recorded_dissent = dissent_list.minutes_recorded_dissent
    texts = [
        None
        if minutes_recorded_dissent is None
        else minutes_recorded_dissent.printed_decision,
        dissent_list.recorded_dissent.question_text,
    ]
    return [text for text in texts if text is not None]


def _get_dissent_question(
    dissent_lists: list[_DissentList], report: Optional[Report]
) -> _DissentQuestion:
    first_list = dissent_lists[0]
    return _DissentQuestion(
        dissent_lists=tuple(dissent_lists),
        label=get_dissent_label(
            _get_question_texts(first_list),
            first_list.result_line,
            report is not None and report.report_type == ReportType.MOTION,
        ),
        decision=get_dissent_decision(
            _get_decision_texts(first_list), first_list.result_line
        ),
    )


def _get_dissent_questions(
    dissent_lists: list[_DissentList], report: Optional[Report]
) -> list[_DissentQuestion]:
    dissent_lists_in_order = _get_dissent_lists_in_order(dissent_lists)
    question_lists = [[dissent_lists_in_order[0]]]
    for previous_list, dissent_list in pairwise(dissent_lists_in_order):
        if _is_same_question(previous_list, dissent_list):
            question_lists[-1].append(dissent_list)
        else:
            question_lists.append([dissent_list])
    return [
        _get_dissent_question(dissent_lists_of_question, report)
        for dissent_lists_of_question in question_lists
    ]


def _get_member_choices(
    question: _DissentQuestion,
) -> set[tuple[int | str, RecordedDissentChoice]]:
    return {
        (_get_member_key(member), dissent_list.recorded_dissent.choice)
        for dissent_list in question.dissent_lists
        for member in dissent_list.members
    }


# NOTE: questions in a row share one table row when the same members answered them the same way and the House decided them the same way
def _get_table_rows(
    questions: list[_DissentQuestion],
) -> list[list[_DissentQuestion]]:
    table_rows = [[questions[0]]]
    for previous_question, question in pairwise(questions):
        if question.decision == previous_question.decision and _get_member_choices(
            question
        ) == _get_member_choices(previous_question):
            table_rows[-1].append(question)
        else:
            table_rows.append([question])
    return table_rows


def _get_member_lookup(
    dissent_lists: list[_DissentList], session: Session
) -> _MemberLookup:
    membership_ids = sorted(
        {
            member.speaker_id
            for dissent_list in dissent_lists
            for member in dissent_list.members
            if member.speaker_id is not None
        }
    )
    membership_id_to_party_affiliations: dict[int, list[PartyAffiliation]] = {}
    for party_affiliation in CRUDPartyAffiliation(session).get_all_by_membership_ids(
        membership_ids
    ):
        membership_id_to_party_affiliations.setdefault(
            party_affiliation.speaker_id, []
        ).append(party_affiliation)
    return _MemberLookup(
        membership_id_to_membership={
            membership.id: membership
            for membership in CRUDMembership(session).get_by_ids(membership_ids)
        },
        membership_id_to_person=get_membership_id_to_person(membership_ids, session),
        membership_id_to_party_affiliations=membership_id_to_party_affiliations,
        sitting_date_and_membership_id_to_location_name=CRUDAttendance(
            session
        ).get_sitting_date_and_membership_id_to_location_name_by_sitting_dates(
            sorted(
                {
                    get_sitting_date_text(dissent_list.recorded_dissent.sitting_date)
                    for dissent_list in dissent_lists
                }
            )
        ),
    )


def _get_dissent_member_data(
    member: RecordedDissentMember,
    choice: RecordedDissentChoice,
    sitting_date: date,
    member_lookup: _MemberLookup,
) -> DissentMemberData:
    if member.speaker_id is None:
        return DissentMemberData(
            printed_name=member.printed_name,
            choice=choice,
            person_id=None,
            person_slug=None,
            person_name=None,
            constituency="",
            party=None,
        )
    person = member_lookup.membership_id_to_person.get(member.speaker_id)
    return DissentMemberData(
        printed_name=member.printed_name,
        choice=choice,
        person_id=None if person is None else person.id,
        person_slug=None if person is None else get_person_slug(person.canonical_name),
        person_name=None if person is None else person.canonical_name,
        constituency=member_lookup.sitting_date_and_membership_id_to_location_name.get(
            (get_sitting_date_text(sitting_date), member.speaker_id), ""
        ),
        party=get_party_on_date(
            member_lookup.membership_id_to_membership[member.speaker_id],
            member_lookup.membership_id_to_party_affiliations.get(
                member.speaker_id, []
            ),
            sitting_date,
        )
        or None,
    )


def _get_dissent_minutes_data(
    question: _DissentQuestion, minutes_id_to_minutes: dict[int, Minutes]
) -> Optional[DissentMinutesData]:
    for dissent_list in question.dissent_lists:
        if dissent_list.minutes_recorded_dissent is None:
            continue
        if any(
            member.list_source == RecordedDissentSource.MINUTES
            for member in dissent_list.members
        ):
            minutes = minutes_id_to_minutes[
                dissent_list.minutes_recorded_dissent.minutes_id
            ]
            return DissentMinutesData(
                sitting_date=minutes.sitting_date, file_url=minutes.file_url
            )
    return None


def _get_dissent_data(
    questions: list[_DissentQuestion],
    report: Optional[Report],
    member_lookup: _MemberLookup,
    minutes_id_to_minutes: dict[int, Minutes],
) -> DissentData:
    first_question = questions[0]
    recorded_dissent = first_question.dissent_lists[0].recorded_dissent
    members = [
        _get_dissent_member_data(
            member,
            dissent_list.recorded_dissent.choice,
            recorded_dissent.sitting_date,
            member_lookup,
        )
        for dissent_list in first_question.dissent_lists
        for member in dissent_list.members
    ]
    choices = [member.choice for member in members]
    return DissentData(
        id=recorded_dissent.id,
        sitting_date=recorded_dissent.sitting_date,
        parliament_number=recorded_dissent.parliament_number,
        report_slug=None if report is None else get_report_slug(report.report_id),
        report_title=None if report is None else report.title,
        speech_ordinal=recorded_dissent.speech_ordinal,
        label=get_shared_row_label([question.label for question in questions]),
        question_count=len(questions),
        decision=first_question.decision,
        dissent_count=choices.count(RecordedDissentChoice.DISSENT),
        abstention_count=choices.count(RecordedDissentChoice.ABSTENTION),
        members=members,
        minutes=_get_dissent_minutes_data(first_question, minutes_id_to_minutes),
    )


def _get_debate_key(dissent_list: _DissentList) -> tuple[date, str]:
    recorded_dissent = dissent_list.recorded_dissent
    return (recorded_dissent.sitting_date, recorded_dissent.sprs_report_id or "")


def get_all_dissents(session: Session) -> GetAllDissentsResponse:
    recorded_dissents = [
        recorded_dissent
        for recorded_dissent in CRUDRecordedDissent(session).get_all()
        if recorded_dissent.sprs_report_id is None
        or not is_report_slug_taken_down(recorded_dissent.sprs_report_id)
    ]
    report_id_to_report = {
        report.report_id: report
        for report in CRUDReport(session).get_all_by_report_ids(
            sorted(
                {
                    recorded_dissent.sprs_report_id
                    for recorded_dissent in recorded_dissents
                    if recorded_dissent.sprs_report_id is not None
                }
            )
        )
    }
    dissent_lists = _get_dissent_lists(recorded_dissents, report_id_to_report, session)
    member_lookup = _get_member_lookup(dissent_lists, session)
    minutes_id_to_minutes = {
        minutes.id: minutes
        for minutes in CRUDMinutes(session).get_by_ids(
            [
                dissent_list.minutes_recorded_dissent.minutes_id
                for dissent_list in dissent_lists
                if dissent_list.minutes_recorded_dissent is not None
            ]
        )
    }
    dissents: list[DissentData] = []
    for (_, sprs_report_id), dissent_lists_of_debate in groupby(
        sorted(dissent_lists, key=_get_debate_key, reverse=True), key=_get_debate_key
    ):
        report = report_id_to_report.get(sprs_report_id)
        dissents.extend(
            _get_dissent_data(questions, report, member_lookup, minutes_id_to_minutes)
            for questions in _get_table_rows(
                _get_dissent_questions(list(dissent_lists_of_debate), report)
            )
        )
    return GetAllDissentsResponse(
        dissents=dissents,
        total_count=sum(dissent.question_count for dissent in dissents),
    )
