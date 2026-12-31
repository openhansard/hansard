import re
from datetime import date
from itertools import dropwhile
from typing import Optional

from sqlmodel import Session

from crud.act import CRUDAct
from crud.act_history_entry import CRUDActHistoryEntry
from crud.attendance import CRUDAttendance
from crud.budget_report import CRUDBudgetReport
from crud.division import CRUDDivision
from crud.division_vote import CRUDDivisionVote
from crud.minutes import CRUDMinutes
from crud.minutes_division import CRUDMinutesDivision
from crud.report import CRUDReport
from crud.report_asker import CRUDReportAsker
from crud.report_asker_repeat import CRUDReportAskerRepeat
from crud.report_picture import CRUDReportPicture
from crud.report_recheck import CRUDReportRecheck
from crud.speech import CRUDSpeech
from database.budget_report import BudgetReport
from database.division import Division
from database.division_vote import DivisionVote
from database.minutes import Minutes
from database.person import Person
from database.report import Report
from database.report_asker import ReportAsker
from database.report_picture import ReportPicture
from database.speech import Speech
from enums import (
    BudgetReportKind,
    DivisionCountSource,
    DivisionListStatus,
    DivisionVoteListSource,
    ReportRecheckOutcome,
    ReportType,
    SearchEndpoint,
    SpeechKind,
    SpeechLinkStatus,
)
from exceptions.report import (
    ReportNotFoundException,
    ReportPictureNotFoundException,
    ReportTakenDownException,
)
from middleware.bill_part import (
    ReportBill,
    get_linked_report_bills,
    get_report_bill,
    get_report_bill_part,
)
from middleware.division_question import get_division_question_data
from middleware.membership import get_membership_id_to_person
from middleware.report_debate import get_report_debate_reports
from middleware.report_link import (
    LinkedReport,
    get_ordering_report,
    get_report_id_to_linked_reports,
)
from middleware.search_slot import hold_search_slot
from middleware.select_committee_report import get_bill_id_to_select_committee_reports
from middleware.takedown import is_report_slug_taken_down
from schemas.division import DivisionQuestionData
from schemas.report import (
    AskerData,
    AskerRepeatData,
    ContinuedReportData,
    GetReportMatchedWordsResponse,
    GetReportResponse,
    ReferencedReportData,
    ReportBillActData,
    ReportBillData,
    ReportBillReportData,
    ReportDebateReportData,
    ReportDivisionData,
    ReportDivisionNoteData,
    ReportDivisionVoteData,
    ReportDivisionWithoutNamesData,
    ReportLinkedBillData,
    ReportPictureData,
    SpeechData,
    SpeechLinkData,
    TypedCopyData,
)
from schemas.report_link import GetReportLinksResponse, ReportLinkData
from schemas.select_committee_report import SelectCommitteeReportData
from utils.law_name import get_law_name
from utils.marked_words import get_marked_words, get_quoted_texts
from utils.official_record import get_official_record_url
from utils.person_slug import get_person_slug
from utils.report_link import is_parliamentary_question
from utils.report_slug import get_report_id_candidates, get_report_slug
from utils.report_title import get_whitespace_collapsed_title
from utils.search_query import (
    get_pattern_marked_terms,
    get_search_query_groups,
    get_stemmed_websearch_query,
    get_wildcard_words_pattern,
)
from utils.singapore_date import get_singapore_date
from utils.sitting_date import get_sitting_date_text
from utils.speaker_label import (
    CHAIR_SPEAKER_LABEL_PATTERN,
    is_chair_speaker_label,
    is_shared_role_speaker_label,
)
from utils.speech_link import (
    get_linked_speech_ordinal,
    get_ordinal_to_anchor_after_note,
    get_speech_anchor,
    get_uncounted_heading_ordinals,
)

_EMPTY_ANCHOR = ""
_DIVISION_LIST_LINE_MAX_LENGTH = 70
_ENCODED_FRAGMENT_SEPARATOR = "%23"
_FRAGMENT_SEPARATOR = "#"
_ONLY_MATCH_COUNT = 1
_OLD_ADDRESS_MATCH_LIMIT = 2
_BILL_REPORT_TYPES = (ReportType.BILL, ReportType.BILL_INTRODUCTION)
# NOTE: the record titles the Bill APPROPRIATION BILL to 1963 and SUPPLY BILL from 1964
_SUPPLY_BILL_TITLE_PATTERN = re.compile(
    r"\b(?:supply|appropriation)\s+bill\b", re.IGNORECASE
)


def _get_validated_report(report_slug: str, session: Session) -> Report:
    for report_id in get_report_id_candidates(report_slug):
        report = CRUDReport(session).get_by_report_id(report_id)
        if report is None:
            continue
        if is_report_slug_taken_down(report.report_id):
            raise ReportTakenDownException
        return report
    raise ReportNotFoundException


def _get_speech_data(
    speech: Speech,
    anchor: str,
    is_shared_role_credit: bool,
    membership_id_to_person: dict[int, Person],
) -> SpeechData:
    person = (
        membership_id_to_person.get(speech.speaker_id)
        if speech.speaker_id is not None
        else None
    )
    if person is None:
        return SpeechData(
            ordinal=speech.ordinal,
            speaker_label=speech.speaker or "",
            language_note=speech.language_note,
            transcript=speech.transcript,
            kind=speech.kind,
            person_id=None,
            person_slug="",
            person_name="",
            is_shared_role_credit=False,
            anchor=anchor,
            column_start=speech.column_start,
            column_note=speech.column_note,
            column_suggested=speech.column_suggested,
        )
    return SpeechData(
        ordinal=speech.ordinal,
        speaker_label=speech.speaker or "",
        language_note=speech.language_note,
        transcript=speech.transcript,
        kind=speech.kind,
        person_id=person.id,
        person_slug=get_person_slug(person.canonical_name),
        person_name=person.canonical_name,
        is_shared_role_credit=is_shared_role_credit,
        anchor=anchor,
        column_start=speech.column_start,
        column_note=speech.column_note,
        column_suggested=speech.column_suggested,
    )


def _get_report_asker_id_to_repeat_of(
    askers: list[ReportAsker], session: Session
) -> dict[int, list[AskerRepeatData]]:
    if not askers:
        return {}
    report_asker_repeats = CRUDReportAskerRepeat(session).get_all_by_report_asker_ids(
        [asker.id for asker in askers]
    )
    kept_report_id_to_kept_report = {
        kept_report.id: kept_report
        for kept_report in CRUDReport(session).get_by_ids(
            [repeat.kept_report_id for repeat in report_asker_repeats]
        )
        if not is_report_slug_taken_down(kept_report.report_id)
    }
    report_asker_id_to_repeat_of: dict[int, list[AskerRepeatData]] = {}
    for report_asker_repeat in sorted(
        (
            repeat
            for repeat in report_asker_repeats
            if repeat.kept_report_id in kept_report_id_to_kept_report
        ),
        key=lambda repeat: (
            kept_report_id_to_kept_report[repeat.kept_report_id].sitting_date,
            repeat.kept_report_id,
        ),
    ):
        kept_report = kept_report_id_to_kept_report[report_asker_repeat.kept_report_id]
        report_asker_id_to_repeat_of.setdefault(
            report_asker_repeat.report_asker_id, []
        ).append(
            AskerRepeatData(
                kind=report_asker_repeat.kind,
                report_slug=get_report_slug(kept_report.report_id),
                title=kept_report.title,
                sitting_date=kept_report.sitting_date.date(),
            )
        )
    return report_asker_id_to_repeat_of


def _get_continued_report_data(
    report: Report, session: Session
) -> list[ContinuedReportData]:
    continued_reports = sorted(
        (
            continued_report
            for continued_report in CRUDReport(session).get_by_ids(
                CRUDReportAsker(session).get_all_continued_report_ids_by_kept_report_id(
                    report.id
                )
            )
            if not is_report_slug_taken_down(continued_report.report_id)
        ),
        key=lambda continued_report: (
            continued_report.sitting_date,
            continued_report.id,
        ),
    )
    return [
        ContinuedReportData(
            report_slug=get_report_slug(continued_report.report_id),
            title=continued_report.title,
            sitting_date=continued_report.sitting_date.date(),
        )
        for continued_report in continued_reports
    ]


def _get_asker_data(
    askers: list[ReportAsker],
    membership_id_to_person: dict[int, Person],
    report_asker_id_to_repeat_of: dict[int, list[AskerRepeatData]],
) -> list[AskerData]:
    asker_data: list[AskerData] = []
    for asker in askers:
        person = (
            membership_id_to_person.get(asker.speaker_id)
            if asker.speaker_id is not None
            else None
        )
        if person is None:
            continue
        reader_person = (
            membership_id_to_person.get(asker.reader_speaker_id)
            if asker.reader_speaker_id is not None
            else None
        )
        asker_data.append(
            AskerData(
                person_id=person.id,
                person_slug=get_person_slug(person.canonical_name),
                person_name=person.canonical_name,
                printed_name=asker.printed_name,
                reader_person_name=(
                    reader_person.canonical_name if reader_person is not None else ""
                ),
                repeat_of=report_asker_id_to_repeat_of.get(asker.id, []),
            )
        )
    return asker_data


def _get_speech_link_data(
    ordinal_to_anchor: dict[int, str],
    ordinal_to_anchor_after_note: dict[int, str],
    uncounted_heading_ordinals: frozenset[int],
    speech_ordinal: Optional[int],
    speech_anchor: Optional[str],
) -> Optional[SpeechLinkData]:
    if speech_ordinal is None or speech_anchor is None:
        return None
    requested_anchor = get_speech_anchor(speech_anchor)
    if requested_anchor == _EMPTY_ANCHOR:
        return None
    linked_ordinal = get_linked_speech_ordinal(
        ordinal_to_anchor,
        ordinal_to_anchor_after_note,
        uncounted_heading_ordinals,
        speech_ordinal,
        requested_anchor,
    )
    if linked_ordinal is None:
        return SpeechLinkData(status=SpeechLinkStatus.MISSING, ordinal=None)
    if linked_ordinal == speech_ordinal:
        return SpeechLinkData(status=SpeechLinkStatus.FOUND, ordinal=linked_ordinal)
    return SpeechLinkData(status=SpeechLinkStatus.MOVED, ordinal=linked_ordinal)


def _get_text_change_found_date(report: Report, session: Session) -> Optional[date]:
    content_hash = CRUDReport(session).get_content_hash_by_id(report.id)
    if content_hash is None:
        return None
    first_found_at = CRUDReportRecheck(
        session
    ).get_min_checked_at_by_report_id_and_outcome_and_fetched_content_hash(
        report.report_id, ReportRecheckOutcome.CHANGED, content_hash
    )
    if first_found_at is None:
        return None
    return get_singapore_date(first_found_at)


def _get_referenced_report_data(
    title: str, report_type: ReportType, sitting_reports: list[Report]
) -> Optional[ReferencedReportData]:
    collapsed_title = get_whitespace_collapsed_title(title)
    same_title_reports = [
        sitting_report
        for sitting_report in sitting_reports
        if sitting_report.report_type == report_type
        and get_whitespace_collapsed_title(sitting_report.title) == collapsed_title
    ]
    if len(same_title_reports) != _ONLY_MATCH_COUNT:
        return None
    return ReferencedReportData(
        report_slug=get_report_slug(same_title_reports[0].report_id),
        title=same_title_reports[0].title,
    )


def _get_sitting_neighbour_data(
    sitting_reports: list[Report], neighbour_index: int
) -> Optional[ReferencedReportData]:
    if not 0 <= neighbour_index < len(sitting_reports):
        return None
    neighbour = sitting_reports[neighbour_index]
    return ReferencedReportData(
        report_slug=get_report_slug(neighbour.report_id), title=neighbour.title
    )


def _get_sitting_reports(report: Report, session: Session) -> list[Report]:
    return [
        sitting_report
        for sitting_report in CRUDReport(session).get_all_by_sitting_date(
            report.sitting_date
        )
        if not is_report_slug_taken_down(sitting_report.report_id)
    ]


def _get_report_link_data(linked_report: LinkedReport) -> ReportLinkData:
    other_report = linked_report.report
    return ReportLinkData(
        relation=linked_report.relation,
        report_slug=get_report_slug(other_report.report_id),
        title=other_report.title,
        subtitle=other_report.subtitle or "",
        report_type=other_report.report_type,
        sitting_date=other_report.sitting_date.date(),
        printed_citation=linked_report.report_link.printed_citation,
    )


def get_report_links(report_slug: str, session: Session) -> GetReportLinksResponse:
    report = _get_validated_report(report_slug, session)
    return GetReportLinksResponse(
        links=[
            _get_report_link_data(linked_report)
            for linked_report in sorted(
                get_report_id_to_linked_reports([report], session)[report.report_id],
                key=lambda linked_report: (
                    get_ordering_report(linked_report).sitting_date,
                    get_report_slug(get_ordering_report(linked_report).report_id),
                    linked_report.cited_report is not None,
                    linked_report.report.sitting_date,
                    get_report_slug(linked_report.report.report_id),
                ),
            )
        ]
    )


def _is_act_made_by_bill(printed_title: str, act_title: str) -> bool:
    return get_law_name(printed_title) == get_law_name(act_title)


def _get_bill_id_to_acts(
    bill_ids: list[int], session: Session
) -> dict[int, list[ReportBillActData]]:
    entries = CRUDActHistoryEntry(session).get_all_by_bill_ids(bill_ids)
    acts = CRUDAct(session).get_all_by_bill_ids(bill_ids)
    act_id_to_act = {
        act.id: act
        for act in [
            *CRUDAct(session).get_by_ids(sorted({entry.act_id for entry in entries})),
            *acts,
        ]
    }
    bill_id_to_act_ids: dict[int, set[int]] = {}
    for entry in entries:
        if entry.bill_id is not None:
            bill_id_to_act_ids.setdefault(entry.bill_id, set()).add(entry.act_id)
    for act in acts:
        if act.bill_id is not None:
            bill_id_to_act_ids.setdefault(act.bill_id, set()).add(act.id)
    return {
        bill_id: [
            ReportBillActData(
                sso_code=act_id_to_act[act_id].sso_code,
                title=act_id_to_act[act_id].title,
                is_made_by_bill=act_id_to_act[act_id].bill_id == bill_id
                or any(
                    _is_act_made_by_bill(
                        entry.printed_title, act_id_to_act[act_id].title
                    )
                    for entry in entries
                    if entry.act_id == act_id and entry.bill_id == bill_id
                ),
            )
            for act_id in sorted(
                act_ids, key=lambda act_id: act_id_to_act[act_id].sso_code
            )
        ]
        for bill_id, act_ids in bill_id_to_act_ids.items()
    }


def _get_report_linked_bill_data(
    report_bill: ReportBill,
    bill_id_to_acts: dict[int, list[ReportBillActData]],
    bill_id_to_select_committee_reports: dict[int, list[SelectCommitteeReportData]],
) -> ReportLinkedBillData:
    bill_id = report_bill.visible_bill.bill.id
    return ReportLinkedBillData(
        title=report_bill.visible_bill.bill.title,
        bill_text_url=report_bill.visible_bill.bill.bill_text_url,
        reports=[
            ReportBillReportData(
                report_slug=get_report_slug(reading_report.report_id),
                title=reading_report.title,
                sitting_date=reading_report.sitting_date.date(),
                stages=list(
                    dict.fromkeys(
                        stage_line.stage
                        for stage_line in report_bill.sprs_report_id_to_stage_lines.get(
                            reading_report.report_id, []
                        )
                    )
                ),
            )
            for reading_report in report_bill.reading_reports
        ],
        select_committee_reports=bill_id_to_select_committee_reports.get(bill_id, []),
        acts=bill_id_to_acts.get(bill_id, []),
    )


# NOTE: a report whose first speaker outside the chair is not matched to a person has none, never the next speaker who is, as on the sitting page's server text
def _get_report_id_to_first_speaker_name(
    reports: list[Report], session: Session
) -> dict[int, str]:
    first_speeches = CRUDSpeech(
        session
    ).get_all_first_by_report_ids_excluding_speaker_pattern(
        [report.id for report in reports], CHAIR_SPEAKER_LABEL_PATTERN
    )
    membership_id_to_person = get_membership_id_to_person(
        sorted(
            {
                speech.speaker_id
                for speech in first_speeches
                if speech.speaker_id is not None
            }
        ),
        session,
    )
    return {
        speech.report_id: membership_id_to_person[speech.speaker_id].canonical_name
        for speech in first_speeches
        if speech.report_id is not None and speech.speaker_id in membership_id_to_person
    }


def _get_report_debate_reports_data(
    report: Report,
    report_bill: Optional[ReportBillData],
    sitting_reports: list[Report],
    session: Session,
) -> Optional[list[ReportDebateReportData]]:
    if report_bill is not None:
        return None
    debate_reports = get_report_debate_reports(report, sitting_reports, session)
    if debate_reports is None:
        return None
    report_id_to_first_speaker_name = _get_report_id_to_first_speaker_name(
        debate_reports, session
    )
    return [
        ReportDebateReportData(
            report_slug=get_report_slug(debate_report.report_id),
            sitting_date=debate_report.sitting_date.date(),
            title=debate_report.title,
            report_type=debate_report.report_type,
            first_speaker_name=report_id_to_first_speaker_name.get(debate_report.id),
        )
        for debate_report in debate_reports
    ]


def _get_report_bill_data(report: Report, session: Session) -> Optional[ReportBillData]:
    report_bill = get_report_bill(report, session)
    if report_bill is None:
        return None
    linked_report_bills = get_linked_report_bills(report_bill, session)
    lapsed_bill_report_bills = linked_report_bills.lapsed_bills
    passed_report_bill = linked_report_bills.passed_bill
    bill_ids = [
        report_bill.visible_bill.bill.id,
        *[
            linked_report_bill.visible_bill.bill.id
            for linked_report_bill in [
                *([passed_report_bill] if passed_report_bill is not None else []),
                *lapsed_bill_report_bills,
            ]
        ],
    ]
    bill_id_to_select_committee_reports = get_bill_id_to_select_committee_reports(
        bill_ids, session
    )
    bill_id_to_acts = _get_bill_id_to_acts(bill_ids, session)

    return ReportBillData(
        **dict(
            _get_report_linked_bill_data(
                report_bill, bill_id_to_acts, bill_id_to_select_committee_reports
            )
        ),
        report_part=get_report_bill_part(report, report_bill, session),
        passed_bill=(
            None
            if passed_report_bill is None
            else _get_report_linked_bill_data(
                passed_report_bill,
                bill_id_to_acts,
                bill_id_to_select_committee_reports,
            )
        ),
        lapsed_bills=[
            _get_report_linked_bill_data(
                lapsed_report_bill,
                bill_id_to_acts,
                bill_id_to_select_committee_reports,
            )
            for lapsed_report_bill in lapsed_bill_report_bills
        ],
    )


def _is_division_list_line(speech: Speech) -> bool:
    return (
        speech.speaker is None
        and speech.kind == SpeechKind.UNCLASSIFIED
        and len(speech.transcript) <= _DIVISION_LIST_LINE_MAX_LENGTH
    )


def _get_non_chair_speech_ordinal_after_division_list(
    count_line_ordinal: int, speeches: list[Speech]
) -> Optional[int]:
    speeches_after_count_line = [
        speech for speech in speeches if speech.ordinal > count_line_ordinal
    ]
    for speech in dropwhile(_is_division_list_line, speeches_after_count_line):
        if speech.kind == SpeechKind.PROCEDURAL:
            return None
        if speech.speaker is not None and not is_chair_speaker_label(speech.speaker):
            return speech.ordinal
    return None


def _get_question_text(division: Division) -> Optional[str]:
    question = get_division_question_data(division)
    if question is None:
        return None
    return question.text


def _get_division_note_data(
    report_id: str, speeches: list[Speech], session: Session
) -> list[ReportDivisionNoteData]:
    division_notes: list[ReportDivisionNoteData] = []
    for division in CRUDDivision(session).get_all_by_sprs_report_id_and_list_status(
        report_id, DivisionListStatus.COUNTS_DISAGREE
    ):
        if division.speech_ordinal is None:
            continue
        division_notes.append(
            ReportDivisionNoteData(
                count_line_ordinal=division.speech_ordinal,
                non_chair_speech_ordinal=_get_non_chair_speech_ordinal_after_division_list(
                    division.speech_ordinal, speeches
                ),
                is_list_before_count_line=division.count_source
                == DivisionCountSource.SPOKEN_TOTAL,
                question_text=_get_question_text(division),
            )
        )
    return division_notes


def _get_division_vote_data(
    vote: DivisionVote,
    membership_id_to_person: dict[int, Person],
    membership_id_to_location_name: dict[int, str],
) -> ReportDivisionVoteData:
    if vote.speaker_id is None or vote.speaker_id not in membership_id_to_person:
        return ReportDivisionVoteData(
            printed_name=vote.printed_name,
            vote_choice=vote.vote_choice,
            party=vote.party,
            is_party_uncertain=vote.is_party_uncertain,
            person_id=None,
            person_slug=None,
            person_name=None,
            constituency="",
        )
    person = membership_id_to_person[vote.speaker_id]
    return ReportDivisionVoteData(
        printed_name=vote.printed_name,
        vote_choice=vote.vote_choice,
        party=vote.party,
        is_party_uncertain=vote.is_party_uncertain,
        person_id=person.id,
        person_slug=get_person_slug(person.canonical_name),
        person_name=person.canonical_name,
        constituency=membership_id_to_location_name.get(vote.speaker_id, ""),
    )


def _get_division_id_to_paired_minutes(
    division_ids: list[int], session: Session
) -> dict[int, Minutes]:
    division_id_to_minutes_id: dict[int, int] = {}
    for minutes_division in CRUDMinutesDivision(session).get_all_by_division_ids(
        division_ids
    ):
        division_id_to_minutes_id.setdefault(
            minutes_division.division_id, minutes_division.minutes_id
        )
    minutes_id_to_minutes = {
        minutes.id: minutes
        for minutes in CRUDMinutes(session).get_by_ids(
            sorted(set(division_id_to_minutes_id.values()))
        )
    }
    return {
        division_id: minutes_id_to_minutes[minutes_id]
        for division_id, minutes_id in division_id_to_minutes_id.items()
    }


def _get_division_data(
    count_line_ordinal: int,
    question: Optional[DivisionQuestionData],
    votes: list[DivisionVote],
    membership_id_to_person: dict[int, Person],
    membership_id_to_location_name: dict[int, str],
    minutes: Optional[Minutes],
) -> ReportDivisionData:
    hansard_votes = [
        vote for vote in votes if vote.list_source == DivisionVoteListSource.HANSARD
    ]
    if hansard_votes:
        return ReportDivisionData(
            count_line_ordinal=count_line_ordinal,
            list_source=DivisionVoteListSource.HANSARD,
            minutes_sitting_date=None,
            minutes_file_url=None,
            question=question,
            votes=[
                _get_division_vote_data(
                    vote, membership_id_to_person, membership_id_to_location_name
                )
                for vote in hansard_votes
            ],
        )
    return ReportDivisionData(
        count_line_ordinal=count_line_ordinal,
        list_source=DivisionVoteListSource.MINUTES,
        minutes_sitting_date=None if minutes is None else minutes.sitting_date,
        minutes_file_url=None if minutes is None else minutes.file_url,
        question=question,
        votes=[
            _get_division_vote_data(
                vote, membership_id_to_person, membership_id_to_location_name
            )
            for vote in votes
        ],
    )


def _get_report_division_data(
    report_id: str, sitting_date: date, session: Session
) -> list[ReportDivisionData]:
    divisions = [
        division
        for division in CRUDDivision(session).get_all_by_sprs_report_id(report_id)
        if division.speech_ordinal is not None
        and division.list_status != DivisionListStatus.COUNTS_DISAGREE
    ]
    if not divisions:
        return []
    division_ids = [division.id for division in divisions]
    votes = CRUDDivisionVote(session).get_all_by_division_ids(division_ids)
    division_id_to_votes: dict[int, list[DivisionVote]] = {}
    for vote in votes:
        division_id_to_votes.setdefault(vote.division_id, []).append(vote)
    membership_id_to_person = get_membership_id_to_person(
        sorted({vote.speaker_id for vote in votes if vote.speaker_id is not None}),
        session,
    )
    membership_id_to_location_name = CRUDAttendance(
        session
    ).get_membership_id_to_location_name_by_sitting_date(
        get_sitting_date_text(sitting_date)
    )
    division_id_to_minutes = _get_division_id_to_paired_minutes(division_ids, session)
    return [
        _get_division_data(
            division.speech_ordinal,
            get_division_question_data(division),
            division_id_to_votes[division.id],
            membership_id_to_person,
            membership_id_to_location_name,
            division_id_to_minutes.get(division.id),
        )
        for division in divisions
        if division.id in division_id_to_votes and division.speech_ordinal is not None
    ]


def _get_division_without_names_data(
    report_id: str, named_count_line_ordinals: set[int], session: Session
) -> list[ReportDivisionWithoutNamesData]:
    divisions_without_names: list[ReportDivisionWithoutNamesData] = []
    for division in CRUDDivision(session).get_all_by_sprs_report_id(report_id):
        if (
            division.speech_ordinal is None
            or division.speech_ordinal in named_count_line_ordinals
            or division.list_status == DivisionListStatus.COUNTS_DISAGREE
        ):
            continue
        divisions_without_names.append(
            ReportDivisionWithoutNamesData(
                count_line_ordinal=division.speech_ordinal,
                question_text=_get_question_text(division),
            )
        )
    return divisions_without_names


def _get_old_address_reports(requested_slug: str, session: Session) -> list[Report]:
    if _ENCODED_FRAGMENT_SEPARATOR in requested_slug:
        return CRUDReport(session).get_all_by_report_ids(
            get_report_id_candidates(
                requested_slug.replace(_ENCODED_FRAGMENT_SEPARATOR, _FRAGMENT_SEPARATOR)
            )
        )
    return CRUDReport(session).get_all_by_report_id_prefix(
        requested_slug + _FRAGMENT_SEPARATOR, _OLD_ADDRESS_MATCH_LIMIT
    )


# NOTE: a link whose %23 became # reaches the server as the part before it, and one whose % was encoded again reaches it with a literal %23. Two or more matches stay unanswered, and a listed report's forms are never answered, so a redirect cannot reveal a hidden address.
def get_report_slug_of_old_address(
    requested_slug: str, session: Session
) -> Optional[str]:
    old_address_reports = _get_old_address_reports(requested_slug, session)
    if len(old_address_reports) != _ONLY_MATCH_COUNT:
        return None
    if is_report_slug_taken_down(old_address_reports[0].report_id):
        return None
    return get_report_slug(old_address_reports[0].report_id)


def _get_report_picture_data(picture: ReportPicture) -> ReportPictureData:
    return ReportPictureData(
        picture_index=picture.picture_index,
        kind=picture.kind,
        follows_ordinal=picture.follows_ordinal,
        sha256=picture.sha256,
        typed_copy=(
            None
            if picture.typed_copy is None
            else TypedCopyData.model_validate(picture.typed_copy)
        ),
    )


# NOTE: budget_report holds rows for Budget reports and Supply Bill readings only, so no other report pays the query
def _get_budget_report(report: Report, session: Session) -> Optional[BudgetReport]:
    is_supply_bill_reading = (
        report.report_type in _BILL_REPORT_TYPES
        and _SUPPLY_BILL_TITLE_PATTERN.search(report.title) is not None
    )
    if report.report_type != ReportType.BUDGET and not is_supply_bill_reading:
        return None
    return CRUDBudgetReport(session).get_by_sprs_report_id(report.report_id)


# NOTE: a head has a page only under these conditions, the same as the sitemap's
def _get_budget_head_code(budget_report: BudgetReport) -> Optional[str]:
    if (
        budget_report.kind != BudgetReportKind.HEAD_DEBATE
        or budget_report.is_on_account
    ):
        return None
    return budget_report.head_code


def get_report(
    report_slug: str,
    speech_ordinal: Optional[int],
    speech_anchor: Optional[str],
    session: Session,
) -> GetReportResponse:
    report = _get_validated_report(report_slug, session)
    speeches = CRUDSpeech(session).get_all_by_report_id(report.id)
    ordinal_to_anchor = {
        speech.ordinal: get_speech_anchor(speech.transcript) for speech in speeches
    }
    speaker_label_to_is_shared_role = {
        speaker_label: is_shared_role_speaker_label(speaker_label)
        for speaker_label in {speech.speaker or "" for speech in speeches}
    }
    askers = (
        CRUDReportAsker(session).get_all_by_report_id(report.id)
        if is_parliamentary_question(report.report_type)
        else []
    )
    membership_ids = sorted(
        {speech.speaker_id for speech in speeches if speech.speaker_id is not None}
        | {asker.speaker_id for asker in askers if asker.speaker_id is not None}
        | {
            asker.reader_speaker_id
            for asker in askers
            if asker.reader_speaker_id is not None
        }
    )
    membership_id_to_person = get_membership_id_to_person(membership_ids, session)
    sitting_reports = _get_sitting_reports(report, session)
    report_index = [sitting_report.id for sitting_report in sitting_reports].index(
        report.id
    )
    report_bill = _get_report_bill_data(report, session)
    divisions = _get_report_division_data(
        report.report_id, report.sitting_date.date(), session
    )
    budget_report = _get_budget_report(report, session)
    return GetReportResponse(
        report_slug=get_report_slug(report.report_id),
        title=report.title,
        subtitle=report.subtitle or "",
        report_type=report.report_type,
        parliament_number=report.parliament_number,
        volume_number=report.volume_number,
        sitting_number=report.sitting_number,
        sitting_date=report.sitting_date.date(),
        official_record_url=get_official_record_url(
            report.report_id, report.report_version, report.html_file_name
        ),
        is_text_available=len(speeches) > 0,
        column_start=report.column_start,
        column_end=report.column_end,
        speeches=[
            _get_speech_data(
                speech,
                ordinal_to_anchor[speech.ordinal],
                speaker_label_to_is_shared_role[speech.speaker or ""],
                membership_id_to_person,
            )
            for speech in speeches
        ],
        askers=_get_asker_data(
            askers,
            membership_id_to_person,
            _get_report_asker_id_to_repeat_of(askers, session),
        ),
        continued_reports=(
            _get_continued_report_data(report, session)
            if is_parliamentary_question(report.report_type)
            else []
        ),
        speech_link=_get_speech_link_data(
            ordinal_to_anchor,
            get_ordinal_to_anchor_after_note(
                {speech.ordinal: speech.transcript for speech in speeches}
            ),
            get_uncounted_heading_ordinals(
                report.report_type,
                report.sitting_date,
                {speech.ordinal: speech.kind for speech in speeches},
            ),
            speech_ordinal,
            speech_anchor,
        ),
        text_change_found_date=_get_text_change_found_date(report, session),
        referenced_written_answer=(
            _get_referenced_report_data(
                report.title,
                ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION,
                sitting_reports,
            )
            if report.report_type == ReportType.ORAL_ANSWER
            else None
        ),
        referencing_oral_answer=(
            _get_referenced_report_data(
                report.title,
                ReportType.ORAL_ANSWER,
                sitting_reports,
            )
            if report.report_type == ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION
            else None
        ),
        previous_report=_get_sitting_neighbour_data(sitting_reports, report_index - 1),
        next_report=_get_sitting_neighbour_data(sitting_reports, report_index + 1),
        bill=report_bill,
        debate_reports=_get_report_debate_reports_data(
            report, report_bill, sitting_reports, session
        ),
        division_notes=_get_division_note_data(report.report_id, speeches, session),
        divisions=divisions,
        divisions_without_names=_get_division_without_names_data(
            report.report_id,
            {division.count_line_ordinal for division in divisions},
            session,
        ),
        pictures=[
            _get_report_picture_data(picture)
            for picture in CRUDReportPicture(session).get_all_by_report_id(report.id)
        ],
        budget_financial_year=(
            None if budget_report is None else budget_report.financial_year
        ),
        budget_head_code=(
            None if budget_report is None else _get_budget_head_code(budget_report)
        ),
    )


def get_report_picture(
    report_slug: str, sha256: str, session: Session
) -> ReportPicture:
    report = _get_validated_report(report_slug, session)
    picture = CRUDReportPicture(session).get_by_report_id_and_sha256(report.id, sha256)
    if picture is None:
        raise ReportPictureNotFoundException
    return picture


def get_report_matched_words(
    report_slug: str, words: str, session: Session
) -> GetReportMatchedWordsResponse:
    with hold_search_slot(SearchEndpoint.MATCHED_WORDS):
        report = _get_validated_report(report_slug, session)
        search_query_groups = get_search_query_groups(words)
        marked_terms = get_pattern_marked_terms(search_query_groups)
        stemmed_websearch_query = get_stemmed_websearch_query(search_query_groups)
        wildcard_words_pattern = get_wildcard_words_pattern(search_query_groups)
        marked_words = (
            set()
            if stemmed_websearch_query == ""
            else set(
                get_marked_words(
                    CRUDSpeech(
                        session
                    ).get_all_marked_transcripts_by_report_id_and_query(
                        report.id, stemmed_websearch_query
                    )
                )
            )
        )
        wildcard_words = (
            set()
            if wildcard_words_pattern == ""
            else set(
                CRUDSpeech(session).get_all_matched_words_by_report_id_and_pattern(
                    report.id, wildcard_words_pattern
                )
            )
        )
        quoted_texts = (
            []
            if marked_terms == ()
            else get_quoted_texts(
                CRUDSpeech(session).get_all_transcripts_by_report_id_and_marked_terms(
                    report.id, marked_terms
                ),
                marked_terms,
            )
        )
        return GetReportMatchedWordsResponse(
            words=sorted(marked_words | wildcard_words), quoted_texts=quoted_texts
        )
