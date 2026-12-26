from dataclasses import dataclass
from datetime import date
from itertools import pairwise
from typing import Optional

from sqlmodel import Session

from crud.attendance import CRUDAttendance
from crud.division import CRUDDivision
from crud.division_party_count import CRUDDivisionPartyCount
from crud.division_vote import CRUDDivisionVote
from crud.membership import CRUDMembership
from crud.minutes import CRUDMinutes
from crud.minutes_division import CRUDMinutesDivision
from crud.person import CRUDPerson
from crud.report import CRUDReport
from crud.speech import CRUDSpeech
from database.division import Division
from database.division_vote import DivisionVote
from database.person import Person
from database.report import Report
from enums import DivisionListStatus, DivisionVoteChoice, DivisionVoteListSource
from exceptions.division import DivisionNotFoundException
from exceptions.person import PersonNotFoundException
from exceptions.report import ReportTakenDownException
from middleware.division_question import get_division_question_data
from middleware.membership import get_membership_id_to_person
from middleware.takedown import get_taken_down_report_ids, is_report_slug_taken_down
from schemas.division import (
    DivisionData,
    DivisionMinutesData,
    DivisionPartyCountData,
    DivisionVoteData,
    GetAllDivisionsResponse,
    GetDivisionResponse,
    GetPersonDivisionsResponse,
    PersonDivisionData,
)
from utils.division_label import (
    DIVISION_RESULT_LINE_PATTERN,
    SECOND_READING_LABEL,
    THIRD_READING_LABEL,
    get_division_label,
    is_division_named_by_question,
)
from utils.person_slug import get_person_slug
from utils.report_slug import get_report_id_candidates, get_report_slug
from utils.sitting_date import get_sitting_date_text


@dataclass(frozen=True)
class _DivisionSummary:
    label: str
    is_names_listed: bool
    is_same_votes_as_second_reading: bool


# NOTE: a vote with both lists is shown by the names Hansard prints, as the report page shows it
def _get_votes_of_one_list(votes: list[DivisionVote]) -> list[DivisionVote]:
    hansard_votes = [
        vote for vote in votes if vote.list_source == DivisionVoteListSource.HANSARD
    ]
    return hansard_votes or votes


def _get_validated_division(
    report_slug: str, division_number: int, session: Session
) -> Division:
    division = CRUDDivision(session).get_by_sprs_report_ids_and_report_division_number(
        get_report_id_candidates(report_slug), division_number
    )
    if division is None:
        raise DivisionNotFoundException
    if is_report_slug_taken_down(report_slug):
        raise ReportTakenDownException
    return division


def _get_report_id_to_report(
    divisions: list[Division], session: Session
) -> dict[str, Report]:
    report_ids = [
        division.sprs_report_id
        for division in divisions
        if division.sprs_report_id is not None
    ]
    return {
        report.report_id: report
        for report in CRUDReport(session).get_all_by_report_ids(report_ids)
    }


def _get_division_id_to_result_line(
    report_divisions: list[Division],
    report_id_to_report: dict[str, Report],
    session: Session,
) -> dict[int, str]:
    unnamed_divisions = [
        division
        for division in report_divisions
        if not is_division_named_by_question(division.question_text)
    ]
    if not unnamed_divisions:
        return {}
    result_speeches = CRUDSpeech(
        session
    ).get_all_by_report_ids_with_transcript_matching(
        sorted(
            {
                report_id_to_report[division.sprs_report_id].id
                for division in unnamed_divisions
                if division.sprs_report_id is not None
            }
        ),
        DIVISION_RESULT_LINE_PATTERN,
    )
    division_id_to_result_line: dict[int, str] = {}
    for division in unnamed_divisions:
        if division.sprs_report_id is None or division.speech_ordinal is None:
            continue
        # NOTE: a result line belongs to the last vote before it, so the search stops at the report's next vote
        later_ordinals = [
            other.speech_ordinal
            for other in report_divisions
            if other.sprs_report_id == division.sprs_report_id
            and other.speech_ordinal is not None
            and other.speech_ordinal > division.speech_ordinal
        ]
        result_lines = [
            speech.transcript
            for speech in result_speeches
            if speech.report_id == report_id_to_report[division.sprs_report_id].id
            and speech.ordinal > division.speech_ordinal
            and (not later_ordinals or speech.ordinal < min(later_ordinals))
        ]
        if result_lines:
            division_id_to_result_line[division.id] = result_lines[0]
    return division_id_to_result_line


def _get_division_id_to_member_choices(
    report_divisions: list[Division], session: Session
) -> dict[int, set[tuple[int | str, DivisionVoteChoice]]]:
    division_id_to_votes: dict[int, list[DivisionVote]] = {}
    for vote in CRUDDivisionVote(session).get_all_by_division_ids(
        [
            division.id
            for division in report_divisions
            if division.list_status != DivisionListStatus.COUNTS_DISAGREE
        ]
    ):
        division_id_to_votes.setdefault(vote.division_id, []).append(vote)
    return {
        division_id: {
            (
                vote.printed_name if vote.speaker_id is None else vote.speaker_id,
                vote.vote_choice,
            )
            for vote in _get_votes_of_one_list(votes)
            if vote.vote_choice != DivisionVoteChoice.ABSENT
            and vote.vote_choice != DivisionVoteChoice.PAIRED
        }
        for division_id, votes in division_id_to_votes.items()
    }


def _is_same_votes(
    division: Division,
    previous_division: Division,
    division_id_to_member_choices: dict[int, set[tuple[int | str, DivisionVoteChoice]]],
) -> bool:
    member_choices = division_id_to_member_choices.get(division.id)
    return (
        member_choices is not None
        and member_choices == division_id_to_member_choices.get(previous_division.id)
        and division.ayes == previous_division.ayes
        and division.noes == previous_division.noes
        and division.abstentions == previous_division.abstentions
    )


def _get_division_id_to_summary(
    divisions: list[Division],
    report_id_to_report: dict[str, Report],
    session: Session,
) -> dict[int, _DivisionSummary]:
    report_divisions = [
        *CRUDDivision(session).get_all_by_sprs_report_ids(sorted(report_id_to_report)),
        *[division for division in divisions if division.sprs_report_id is None],
    ]
    division_id_to_result_line = _get_division_id_to_result_line(
        report_divisions, report_id_to_report, session
    )
    division_id_to_member_choices = _get_division_id_to_member_choices(
        report_divisions, session
    )
    division_id_to_label = {
        division.id: get_division_label(
            division.question_text, division_id_to_result_line.get(division.id)
        )
        for division in report_divisions
    }
    division_id_to_previous_division = {
        division.id: previous_division
        for previous_division, division in pairwise(report_divisions)
        if previous_division.sprs_report_id == division.sprs_report_id
    }
    return {
        division.id: _DivisionSummary(
            label=division_id_to_label[division.id],
            is_names_listed=division.speech_ordinal is not None
            and division.id in division_id_to_member_choices,
            is_same_votes_as_second_reading=division_id_to_label[division.id]
            == THIRD_READING_LABEL
            and division.id in division_id_to_previous_division
            and division_id_to_label[division_id_to_previous_division[division.id].id]
            == SECOND_READING_LABEL
            and _is_same_votes(
                division,
                division_id_to_previous_division[division.id],
                division_id_to_member_choices,
            ),
        )
        for division in report_divisions
    }


def _get_division_data(
    division: Division,
    report_id_to_report: dict[str, Report],
    summary: _DivisionSummary,
) -> DivisionData:
    report: Optional[Report] = (
        None
        if division.sprs_report_id is None
        else report_id_to_report[division.sprs_report_id]
    )
    return DivisionData(
        id=division.id,
        sitting_date=division.sitting_date,
        parliament_number=division.parliament_number,
        report_slug=None if report is None else get_report_slug(report.report_id),
        report_title=None if report is None else report.title,
        report_type=None if report is None else report.report_type,
        division_number=division.report_division_number,
        speech_ordinal=division.speech_ordinal,
        count_source=division.count_source,
        printed_counts=division.printed_counts,
        ayes=division.ayes,
        noes=division.noes,
        abstentions=division.abstentions,
        absent=division.absent,
        paired=division.paired,
        list_status=division.list_status,
        question=get_division_question_data(division),
        label=summary.label,
        is_names_listed=summary.is_names_listed,
        is_same_votes_as_second_reading=summary.is_same_votes_as_second_reading,
    )


def _get_division_vote_data(
    vote: DivisionVote,
    membership_id_to_person: dict[int, Person],
    membership_id_to_location_name: dict[int, str],
) -> DivisionVoteData:
    person = (
        None
        if vote.speaker_id is None
        else membership_id_to_person.get(vote.speaker_id)
    )
    return DivisionVoteData(
        printed_name=vote.printed_name,
        vote_choice=vote.vote_choice,
        list_source=vote.list_source,
        membership_id=vote.speaker_id,
        person_id=None if person is None else person.id,
        person_slug=None if person is None else get_person_slug(person.canonical_name),
        person_name=None if person is None else person.canonical_name,
        constituency=""
        if vote.speaker_id is None
        else membership_id_to_location_name.get(vote.speaker_id, ""),
        party=vote.party,
        is_party_uncertain=vote.is_party_uncertain,
    )


def _get_division_minutes_data(
    division_id: int, session: Session
) -> Optional[DivisionMinutesData]:
    minutes_divisions = CRUDMinutesDivision(session).get_all_by_division_id(division_id)
    if not minutes_divisions:
        return None
    minutes_division = minutes_divisions[0]
    minutes_id_to_minutes = {
        minutes.id: minutes
        for minutes in CRUDMinutes(session).get_by_ids([minutes_division.minutes_id])
    }
    minutes = minutes_id_to_minutes[minutes_division.minutes_id]
    return DivisionMinutesData(
        sitting_date=minutes.sitting_date,
        printed_counts=minutes_division.printed_counts,
        printed_label=minutes.printed_label,
        file_url=minutes.file_url,
        pairing=minutes_division.pairing,
        list_status=minutes_division.list_status,
        printed_list=minutes_division.printed_list,
    )


def get_all_divisions(
    page: int,
    page_size: int,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_slug: Optional[str],
    session: Session,
) -> GetAllDivisionsResponse:
    sprs_report_ids = (
        None if report_slug is None else get_report_id_candidates(report_slug)
    )
    excluded_report_ids = get_taken_down_report_ids(session)
    divisions = CRUDDivision(session).get_all_filtered(
        parliament_number,
        date_from,
        date_to,
        sprs_report_ids,
        excluded_report_ids,
        limit=page_size + 1,
        offset=(page - 1) * page_size,
    )
    page_divisions = divisions[:page_size]
    report_id_to_report = _get_report_id_to_report(page_divisions, session)
    division_id_to_summary = _get_division_id_to_summary(
        page_divisions, report_id_to_report, session
    )
    return GetAllDivisionsResponse(
        divisions=[
            _get_division_data(
                division, report_id_to_report, division_id_to_summary[division.id]
            )
            for division in page_divisions
        ],
        page=page,
        page_size=page_size,
        has_next_page=len(divisions) > page_size,
        total_count=CRUDDivision(session).get_count_filtered(
            parliament_number,
            date_from,
            date_to,
            sprs_report_ids,
            excluded_report_ids,
        ),
    )


def get_division(
    report_slug: str, division_number: int, session: Session
) -> GetDivisionResponse:
    division = _get_validated_division(report_slug, division_number, session)
    report_id_to_report = _get_report_id_to_report([division], session)
    division_data = _get_division_data(
        division,
        report_id_to_report,
        _get_division_id_to_summary([division], report_id_to_report, session)[
            division.id
        ],
    )
    votes = CRUDDivisionVote(session).get_all_by_division_id(division.id)
    membership_id_to_person = get_membership_id_to_person(
        sorted({vote.speaker_id for vote in votes if vote.speaker_id is not None}),
        session,
    )
    membership_id_to_location_name = CRUDAttendance(
        session
    ).get_membership_id_to_location_name_by_sitting_date(
        get_sitting_date_text(division.sitting_date)
    )
    return GetDivisionResponse(
        **division_data.model_dump(),
        printed_list=division.printed_list,
        votes=[
            _get_division_vote_data(
                vote, membership_id_to_person, membership_id_to_location_name
            )
            for vote in votes
        ],
        party_counts=[
            DivisionPartyCountData(
                list_source=party_count.list_source,
                vote_choice=party_count.vote_choice,
                party=party_count.party,
                member_count=party_count.member_count,
                uncertain_member_count=party_count.uncertain_member_count,
            )
            for party_count in CRUDDivisionPartyCount(session).get_all_by_division_id(
                division.id
            )
        ],
        minutes=_get_division_minutes_data(division.id, session),
    )


def _get_validated_person(person_id: int, session: Session) -> Person:
    person = CRUDPerson(session).get(person_id)
    if person is None:
        raise PersonNotFoundException
    return person


# NOTE: the list the vote's panel shows, so a name only the minutes link gives no row beside a Hansard list
def _get_division_id_to_person_vote(
    person: Person, session: Session
) -> dict[int, DivisionVote]:
    person_votes = CRUDDivisionVote(session).get_all_by_membership_ids(
        [
            membership.id
            for membership in CRUDMembership(session).get_all_by_person_id(person.id)
        ]
    )
    division_ids_with_hansard_list = CRUDDivisionVote(
        session
    ).get_division_ids_by_division_ids_and_list_source(
        sorted({vote.division_id for vote in person_votes}),
        DivisionVoteListSource.HANSARD,
    )
    return {
        vote.division_id: vote
        for vote in person_votes
        if vote.list_source == DivisionVoteListSource.HANSARD
        or vote.division_id not in division_ids_with_hansard_list
    }


def get_person_divisions(
    person_id: int, session: Session
) -> GetPersonDivisionsResponse:
    person = _get_validated_person(person_id, session)
    division_id_to_vote = _get_division_id_to_person_vote(person, session)
    divisions = CRUDDivision(session).get_all_by_ids_excluding_report_ids(
        sorted(division_id_to_vote), get_taken_down_report_ids(session)
    )
    report_id_to_report = _get_report_id_to_report(divisions, session)
    division_id_to_summary = _get_division_id_to_summary(
        divisions, report_id_to_report, session
    )
    return GetPersonDivisionsResponse(
        divisions=[
            PersonDivisionData(
                division=_get_division_data(
                    division, report_id_to_report, division_id_to_summary[division.id]
                ),
                vote_choice=division_id_to_vote[division.id].vote_choice,
            )
            for division in divisions
            if division_id_to_summary[division.id].is_names_listed
        ]
    )
