from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from typing import Optional, Union

from sqlmodel import Session

from crud.amendment import CRUDAmendment
from crud.amendment_person import CRUDAmendmentPerson
from crud.bill import CRUDBill
from crud.bill_report import CRUDBillReport
from crud.membership import CRUDMembership
from crud.motion_result import CRUDMotionResult
from crud.person import CRUDPerson
from crud.put_forward import CRUDPutForward
from crud.report import CRUDReport
from database.amendment import Amendment
from database.amendment_person import AmendmentPerson
from database.bill import Bill
from database.motion_result import MotionResult
from database.person import Person
from database.put_forward import PutForward
from database.report import Report
from enums import (
    AmendmentOutcome,
    AmendmentTarget,
    PutForwardKind,
    PutForwardOutcome,
    PutForwardRole,
)
from exceptions.person import PersonNotFoundException
from middleware.takedown import get_taken_down_report_ids
from schemas.put_forward import (
    GetPersonPutForwardResponse,
    PersonPutForwardData,
    PutForwardPersonData,
    PutForwardResultData,
)
from utils.person_slug import get_person_slug
from utils.report_slug import get_report_slug

_Line = tuple[str, PutForwardKind, int]
_MotionLine = tuple[str, int]
_CreditedRow = Union[PutForward, Amendment, AmendmentPerson]


@dataclass(frozen=True)
class _MotionLookups:
    motion_line_to_result: dict[_MotionLine, MotionResult]
    motion_line_to_agreed_amendments: dict[_MotionLine, list[Amendment]]
    sprs_report_id_to_result_report: dict[str, Report]


@dataclass(frozen=True)
class _PutForwardLookups:
    sprs_report_id_to_report: dict[str, Report]
    sprs_report_id_to_bill_id: dict[str, int]
    bill_id_to_bill: dict[int, Bill]
    bill_id_to_second_reading_put_forwards: dict[int, list[PutForward]]
    sprs_report_id_and_kind_to_put_forwards: dict[
        tuple[str, PutForwardKind], list[PutForward]
    ]
    stand_in_lines: set[_Line]
    motion_lookups: _MotionLookups
    membership_id_to_person: dict[int, Person]


@dataclass(frozen=True)
class _AmendmentSubject:
    bill_id: Optional[int]
    sprs_report_id: Optional[str]
    ordinal: Optional[int]


@dataclass(frozen=True)
class _PrintedLine:
    report: Report
    ordinal: int
    printed_text: Optional[str]


@dataclass(frozen=True)
class _AmendmentLookups:
    sprs_report_id_to_report: dict[str, Report]
    sprs_report_id_to_bill_id: dict[str, int]
    bill_id_to_bill: dict[int, Bill]
    amendment_id_to_people: dict[int, list[AmendmentPerson]]
    membership_id_to_person: dict[int, Person]


def _get_validated_person(person_id: int, session: Session) -> Person:
    person = CRUDPerson(session).get(person_id)
    if person is None:
        raise PersonNotFoundException
    return person


def _get_person_data(person: Person) -> PutForwardPersonData:
    return PutForwardPersonData(
        person_id=person.id,
        person_slug=get_person_slug(person.canonical_name),
        person_name=person.canonical_name,
    )


def _get_membership_id_to_person(
    credited_rows: Sequence[_CreditedRow], session: Session
) -> dict[int, Person]:
    memberships = CRUDMembership(session).get_by_ids(
        sorted(
            {
                credited_row.speaker_id
                for credited_row in credited_rows
                if credited_row.speaker_id is not None
            }
        )
    )
    person_id_to_person = {
        person.id: person
        for person in CRUDPerson(session).get_by_ids(
            sorted(
                {
                    membership.person_id
                    for membership in memberships
                    if membership.person_id is not None
                }
            )
        )
    }
    return {
        membership.id: person_id_to_person[membership.person_id]
        for membership in memberships
        if membership.person_id in person_id_to_person
    }


def _get_other_people(
    credited_rows: Sequence[_CreditedRow],
    membership_id_to_person: dict[int, Person],
    own_person_id: int,
) -> list[PutForwardPersonData]:
    person_id_to_person_data: dict[int, PutForwardPersonData] = {}
    for credited_row in credited_rows:
        if credited_row.speaker_id is None:
            continue
        person = membership_id_to_person.get(credited_row.speaker_id)
        if person is not None and person.id != own_person_id:
            person_id_to_person_data.setdefault(person.id, _get_person_data(person))
    return list(person_id_to_person_data.values())


def _get_first_other_person(
    credited_rows: Sequence[_CreditedRow],
    membership_id_to_person: dict[int, Person],
    own_person_id: int,
) -> Optional[PutForwardPersonData]:
    other_people = _get_other_people(
        credited_rows, membership_id_to_person, own_person_id
    )
    return other_people[0] if other_people else None


def _get_sprs_report_id_to_bill_id(
    sprs_report_id_to_report: dict[str, Report],
    bill_sprs_report_ids: list[str],
    excluded_report_ids: list[int],
    session: Session,
) -> dict[str, int]:
    report_id_to_sprs_report_id = {
        report.id: sprs_report_id
        for sprs_report_id, report in sprs_report_id_to_report.items()
    }
    sprs_report_id_to_bill_id: dict[str, int] = {}
    for bill_report in CRUDBillReport(
        session
    ).get_all_by_sprs_report_ids_excluding_report_ids(
        bill_sprs_report_ids, excluded_report_ids
    ):
        sprs_report_id_to_bill_id.setdefault(
            report_id_to_sprs_report_id[bill_report.report_id], bill_report.bill_id
        )
    return sprs_report_id_to_bill_id


def _get_bill_id_to_second_reading_put_forwards(
    bill_ids: list[int], excluded_report_ids: list[int], session: Session
) -> dict[int, list[PutForward]]:
    bill_reports = CRUDBillReport(session).get_all_by_bill_ids_excluding_report_ids(
        bill_ids, excluded_report_ids
    )
    report_id_to_bill_id = {
        bill_report.report_id: bill_report.bill_id for bill_report in bill_reports
    }
    sprs_report_id_to_bill_id = {
        report.report_id: report_id_to_bill_id[report.id]
        for report in CRUDReport(session).get_by_ids(sorted(report_id_to_bill_id))
    }
    bill_id_to_put_forwards: dict[int, list[PutForward]] = {}
    for put_forward in CRUDPutForward(
        session
    ).get_all_by_sprs_report_ids_excluding_report_ids(
        sorted(sprs_report_id_to_bill_id), excluded_report_ids
    ):
        if put_forward.role == PutForwardRole.SECOND_READING_MOVER:
            bill_id_to_put_forwards.setdefault(
                sprs_report_id_to_bill_id[put_forward.sprs_report_id], []
            ).append(put_forward)
    return bill_id_to_put_forwards


def _get_sprs_report_id_to_visible_report(
    sprs_report_ids: list[str], excluded_report_ids: list[int], session: Session
) -> dict[str, Report]:
    return {
        report.report_id: report
        for report in CRUDReport(session).get_all_by_report_ids(sprs_report_ids)
        if report.id not in excluded_report_ids
    }


def _get_motion_lookups(
    sprs_report_ids: list[str], excluded_report_ids: list[int], session: Session
) -> _MotionLookups:
    motion_results = CRUDMotionResult(session).get_all_by_sprs_report_ids(
        sprs_report_ids
    )
    motion_line_to_agreed_amendments: dict[_MotionLine, list[Amendment]] = {}
    for amendment in CRUDAmendment(
        session
    ).get_all_by_motion_sprs_report_ids_excluding_report_ids(
        sprs_report_ids, excluded_report_ids
    ):
        if (
            amendment.motion_sprs_report_id is not None
            and amendment.motion_ordinal is not None
            and amendment.amends_id is None
            and amendment.outcome == AmendmentOutcome.AGREED
        ):
            motion_line_to_agreed_amendments.setdefault(
                (amendment.motion_sprs_report_id, amendment.motion_ordinal), []
            ).append(amendment)
    return _MotionLookups(
        motion_line_to_result={
            (motion_result.sprs_report_id, motion_result.ordinal): motion_result
            for motion_result in motion_results
        },
        motion_line_to_agreed_amendments=motion_line_to_agreed_amendments,
        sprs_report_id_to_result_report=_get_sprs_report_id_to_visible_report(
            sorted(
                {
                    motion_result.result_sprs_report_id
                    for motion_result in motion_results
                }
            ),
            excluded_report_ids,
            session,
        ),
    )


def _get_lookups(
    own_put_forwards: list[PutForward], excluded_report_ids: list[int], session: Session
) -> _PutForwardLookups:
    sprs_report_ids = sorted(
        {put_forward.sprs_report_id for put_forward in own_put_forwards}
    )
    line_put_forwards = CRUDPutForward(
        session
    ).get_all_by_sprs_report_ids_excluding_report_ids(
        sprs_report_ids, excluded_report_ids
    )
    sprs_report_id_to_report = {
        report.report_id: report
        for report in CRUDReport(session).get_all_by_report_ids(sprs_report_ids)
    }
    sprs_report_id_to_bill_id = _get_sprs_report_id_to_bill_id(
        sprs_report_id_to_report,
        sorted(
            {
                put_forward.sprs_report_id
                for put_forward in own_put_forwards
                if put_forward.kind == PutForwardKind.BILL
            }
        ),
        excluded_report_ids,
        session,
    )
    bill_ids = sorted(set(sprs_report_id_to_bill_id.values()))
    bill_id_to_bill = {bill.id: bill for bill in CRUDBill(session).get_by_ids(bill_ids)}
    bill_id_to_second_reading_put_forwards = (
        _get_bill_id_to_second_reading_put_forwards(
            bill_ids, excluded_report_ids, session
        )
    )
    sprs_report_id_and_kind_to_put_forwards: dict[
        tuple[str, PutForwardKind], list[PutForward]
    ] = {}
    for put_forward in line_put_forwards:
        sprs_report_id_and_kind_to_put_forwards.setdefault(
            (put_forward.sprs_report_id, put_forward.kind), []
        ).append(put_forward)
    motion_lookups = _get_motion_lookups(sprs_report_ids, excluded_report_ids, session)
    return _PutForwardLookups(
        sprs_report_id_to_report=sprs_report_id_to_report,
        sprs_report_id_to_bill_id=sprs_report_id_to_bill_id,
        bill_id_to_bill=bill_id_to_bill,
        bill_id_to_second_reading_put_forwards=bill_id_to_second_reading_put_forwards,
        sprs_report_id_and_kind_to_put_forwards=sprs_report_id_and_kind_to_put_forwards,
        stand_in_lines={
            (put_forward.sprs_report_id, put_forward.kind, put_forward.ordinal)
            for put_forward in line_put_forwards
            if put_forward.role == PutForwardRole.STAND_IN
        },
        motion_lookups=motion_lookups,
        membership_id_to_person=_get_membership_id_to_person(
            [
                *line_put_forwards,
                *(
                    second_reading_put_forward
                    for second_reading_put_forwards in bill_id_to_second_reading_put_forwards.values()
                    for second_reading_put_forward in second_reading_put_forwards
                ),
                *(
                    amendment
                    for amendments in motion_lookups.motion_line_to_agreed_amendments.values()
                    for amendment in amendments
                ),
            ],
            session,
        ),
    )


def _get_put_forwards_with_role(
    put_forwards: list[PutForward], role: PutForwardRole
) -> list[PutForward]:
    return [put_forward for put_forward in put_forwards if put_forward.role == role]


def _get_motion_result(
    put_forward: PutForward,
    movers: list[PutForward],
    motion_line_to_result: dict[_MotionLine, MotionResult],
) -> Optional[MotionResult]:
    lines = [(put_forward.sprs_report_id, put_forward.ordinal)]
    if put_forward.role == PutForwardRole.ALSO_NAMED:
        lines += [(mover.sprs_report_id, mover.ordinal) for mover in movers]
    return next(
        (
            motion_line_to_result[line]
            for line in lines
            if line in motion_line_to_result
        ),
        None,
    )


def _get_motion_results_data(
    motion_result: Optional[MotionResult],
    sprs_report_id_to_result_report: dict[str, Report],
) -> list[PutForwardResultData]:
    if motion_result is None:
        return []
    report = sprs_report_id_to_result_report.get(motion_result.result_sprs_report_id)
    if report is None:
        return []
    return [
        PutForwardResultData(
            outcome=PutForwardOutcome(motion_result.result.value),
            printed_text=motion_result.result_text,
            report_slug=get_report_slug(report.report_id),
            speech_ordinal=motion_result.result_ordinal,
            sitting_date=report.sitting_date.date(),
            is_some=False,
            is_several=False,
        )
    ]


def _get_person_put_forward_data(
    put_forward: PutForward, person: Person, lookups: _PutForwardLookups
) -> Optional[PersonPutForwardData]:
    report = lookups.sprs_report_id_to_report.get(put_forward.sprs_report_id)
    if report is None:
        return None
    bill_id = lookups.sprs_report_id_to_bill_id.get(put_forward.sprs_report_id)
    bill = None if bill_id is None else lookups.bill_id_to_bill.get(bill_id)
    line_put_forwards = lookups.sprs_report_id_and_kind_to_put_forwards[
        (put_forward.sprs_report_id, put_forward.kind)
    ]
    movers = _get_put_forwards_with_role(line_put_forwards, PutForwardRole.MOVER)
    is_mover = put_forward.role == PutForwardRole.MOVER
    is_stand_in = put_forward.role == PutForwardRole.STAND_IN
    motion_lookups = lookups.motion_lookups
    motion_result = _get_motion_result(
        put_forward, movers, motion_lookups.motion_line_to_result
    )
    return PersonPutForwardData(
        id=put_forward.id,
        kind=put_forward.kind,
        role=put_forward.role,
        title=report.title if bill is None else bill.title,
        report_slug=get_report_slug(report.report_id),
        sitting_date=report.sitting_date.date(),
        last_sitting_date=None,
        parliament_number=report.parliament_number,
        on_behalf_of=(
            None
            if is_mover
            and (put_forward.sprs_report_id, put_forward.kind, put_forward.ordinal)
            in lookups.stand_in_lines
            else put_forward.on_behalf_of
        ),
        extract=put_forward.extract,
        also_named=_get_other_people(
            _get_put_forwards_with_role(line_put_forwards, PutForwardRole.ALSO_NAMED),
            lookups.membership_id_to_person,
            person.id,
        ),
        mover=(
            _get_first_other_person(movers, lookups.membership_id_to_person, person.id)
            if put_forward.role == PutForwardRole.ALSO_NAMED
            else None
        ),
        second_reading_mover=(
            _get_first_other_person(
                lookups.bill_id_to_second_reading_put_forwards.get(bill_id, []),
                lookups.membership_id_to_person,
                person.id,
            )
            if is_mover and bill_id is not None
            else None
        ),
        minister=(
            _get_first_other_person(
                [mover for mover in movers if mover.ordinal == put_forward.ordinal],
                lookups.membership_id_to_person,
                person.id,
            )
            if is_stand_in
            else None
        ),
        results=_get_motion_results_data(
            motion_result, motion_lookups.sprs_report_id_to_result_report
        ),
        amended_by=(
            []
            if motion_result is None
            else _get_other_people(
                motion_lookups.motion_line_to_agreed_amendments.get(
                    (motion_result.sprs_report_id, motion_result.ordinal), []
                ),
                lookups.membership_id_to_person,
                person.id,
            )
        ),
    )


def _get_amendment_id_to_own_role(
    moved_amendments: list[Amendment], own_amendment_people: list[AmendmentPerson]
) -> dict[int, PutForwardRole]:
    return {
        **{
            amendment_person.amendment_id: PutForwardRole.STAND_IN
            for amendment_person in own_amendment_people
            if amendment_person.role == PutForwardRole.STAND_IN
        },
        **{
            amendment_person.amendment_id: PutForwardRole.ALSO_NAMED
            for amendment_person in own_amendment_people
            if amendment_person.role == PutForwardRole.ALSO_NAMED
        },
        **{amendment.id: PutForwardRole.MOVER for amendment in moved_amendments},
    }


def _get_amendment_lookups(
    own_amendments: list[Amendment], excluded_report_ids: list[int], session: Session
) -> _AmendmentLookups:
    sprs_report_id_to_report = _get_sprs_report_id_to_visible_report(
        sorted(
            {
                sprs_report_id
                for amendment in own_amendments
                for sprs_report_id in (
                    amendment.sprs_report_id,
                    amendment.outcome_sprs_report_id,
                )
                if sprs_report_id is not None
            }
        ),
        excluded_report_ids,
        session,
    )
    sprs_report_id_to_bill_id = _get_sprs_report_id_to_bill_id(
        sprs_report_id_to_report,
        sorted(
            {
                amendment.sprs_report_id
                for amendment in own_amendments
                if amendment.target == AmendmentTarget.BILL
            }
        ),
        excluded_report_ids,
        session,
    )
    amendment_people = CRUDAmendmentPerson(session).get_all_by_amendment_ids(
        [amendment.id for amendment in own_amendments]
    )
    amendment_id_to_people: dict[int, list[AmendmentPerson]] = {}
    for amendment_person in amendment_people:
        amendment_id_to_people.setdefault(amendment_person.amendment_id, []).append(
            amendment_person
        )
    return _AmendmentLookups(
        sprs_report_id_to_report=sprs_report_id_to_report,
        sprs_report_id_to_bill_id=sprs_report_id_to_bill_id,
        bill_id_to_bill={
            bill.id: bill
            for bill in CRUDBill(session).get_by_ids(
                sorted(set(sprs_report_id_to_bill_id.values()))
            )
        },
        amendment_id_to_people=amendment_id_to_people,
        membership_id_to_person=_get_membership_id_to_person(
            [*own_amendments, *amendment_people], session
        ),
    )


def _get_amendment_bill_id(
    amendment: Amendment, sprs_report_id_to_bill_id: dict[str, int]
) -> Optional[int]:
    if amendment.target != AmendmentTarget.BILL:
        return None
    return sprs_report_id_to_bill_id.get(amendment.sprs_report_id)


def _get_amendment_subject(
    amendment: Amendment,
    sprs_report_id_to_bill_id: dict[str, int],
    amendment_id_to_own_amendment: dict[int, Amendment],
) -> _AmendmentSubject:
    bill_id = _get_amendment_bill_id(amendment, sprs_report_id_to_bill_id)
    if bill_id is not None:
        return _AmendmentSubject(bill_id=bill_id, sprs_report_id=None, ordinal=None)
    if amendment.motion_sprs_report_id is not None:
        return _AmendmentSubject(
            bill_id=None,
            sprs_report_id=amendment.motion_sprs_report_id,
            ordinal=amendment.motion_ordinal,
        )
    # NOTE: the amendments to a motion that has no put_forward row name no motion, so an amendment to one of them joins it, which may be from an earlier sitting
    if amendment.amends_id in amendment_id_to_own_amendment:
        return _get_amendment_subject(
            amendment_id_to_own_amendment[amendment.amends_id],
            sprs_report_id_to_bill_id,
            amendment_id_to_own_amendment,
        )
    return _AmendmentSubject(
        bill_id=None, sprs_report_id=amendment.sprs_report_id, ordinal=None
    )


def _get_printed_line_sort_key(printed_line: _PrintedLine) -> tuple[date, int, int]:
    return (
        printed_line.report.sitting_date.date(),
        printed_line.report.speech_number,
        printed_line.ordinal,
    )


def _get_known_outcome(amendment: Amendment) -> Optional[AmendmentOutcome]:
    if amendment.outcome == AmendmentOutcome.NO_DECISION:
        return amendment.implied_outcome
    return amendment.outcome


def _get_outcome_line(
    amendment: Amendment, sprs_report_id_to_report: dict[str, Report]
) -> Optional[_PrintedLine]:
    if amendment.implied_outcome_ordinal is not None:
        return _PrintedLine(
            report=sprs_report_id_to_report[amendment.sprs_report_id],
            ordinal=amendment.implied_outcome_ordinal,
            printed_text=amendment.implied_outcome_text,
        )
    if amendment.outcome_sprs_report_id is None or amendment.outcome_ordinal is None:
        return _PrintedLine(
            report=sprs_report_id_to_report[amendment.sprs_report_id],
            ordinal=amendment.ordinal,
            printed_text=amendment.outcome_text,
        )
    report = sprs_report_id_to_report.get(amendment.outcome_sprs_report_id)
    if report is None:
        return None
    return _PrintedLine(
        report=report,
        ordinal=amendment.outcome_ordinal,
        printed_text=amendment.outcome_text,
    )


def _get_amendment_results_data(
    amendments: list[Amendment], sprs_report_id_to_report: dict[str, Report]
) -> list[PutForwardResultData]:
    is_some = len({_get_known_outcome(amendment) for amendment in amendments}) > 1
    results: list[PutForwardResultData] = []
    for outcome in AmendmentOutcome:
        if outcome == AmendmentOutcome.NO_DECISION:
            continue
        outcome_amendments = [
            amendment
            for amendment in amendments
            if _get_known_outcome(amendment) == outcome
        ]
        printed_lines = [
            printed_line
            for printed_line in (
                _get_outcome_line(amendment, sprs_report_id_to_report)
                for amendment in outcome_amendments
            )
            if printed_line is not None
        ]
        if not printed_lines:
            continue
        first_line = min(printed_lines, key=_get_printed_line_sort_key)
        results.append(
            PutForwardResultData(
                outcome=PutForwardOutcome(outcome.value),
                printed_text=first_line.printed_text,
                report_slug=get_report_slug(first_line.report.report_id),
                speech_ordinal=first_line.ordinal,
                sitting_date=first_line.report.sitting_date.date(),
                is_some=is_some,
                is_several=len(outcome_amendments) > 1,
            )
        )
    return results


def _get_last_sitting_date(
    amendments: list[Amendment], sprs_report_id_to_report: dict[str, Report]
) -> date:
    outcome_lines = [
        _get_outcome_line(amendment, sprs_report_id_to_report)
        for amendment in amendments
    ]
    return max(
        report.sitting_date.date()
        for report in (
            *(
                sprs_report_id_to_report[amendment.sprs_report_id]
                for amendment in amendments
            ),
            *(
                outcome_line.report
                for outcome_line in outcome_lines
                if outcome_line is not None
            ),
        )
    )


def _get_amendment_row_data(
    amendments: list[Amendment],
    role: PutForwardRole,
    person: Person,
    lookups: _AmendmentLookups,
) -> PersonPutForwardData:
    sprs_report_id_to_report = lookups.sprs_report_id_to_report
    first_report = min(
        (
            sprs_report_id_to_report[amendment.sprs_report_id]
            for amendment in amendments
        ),
        key=lambda report: (report.sitting_date, report.speech_number),
    )
    sitting_date = first_report.sitting_date.date()
    last_sitting_date = _get_last_sitting_date(amendments, sprs_report_id_to_report)
    bill_id = _get_amendment_bill_id(amendments[0], lookups.sprs_report_id_to_bill_id)
    bill = None if bill_id is None else lookups.bill_id_to_bill.get(bill_id)
    amendment_people = [
        amendment_person
        for amendment in amendments
        for amendment_person in lookups.amendment_id_to_people.get(amendment.id, [])
    ]
    is_stood_in_for = role == PutForwardRole.MOVER and any(
        amendment_person.role == PutForwardRole.STAND_IN
        for amendment_person in amendment_people
    )
    first_other_mover = _get_first_other_person(
        amendments, lookups.membership_id_to_person, person.id
    )
    return PersonPutForwardData(
        id=amendments[0].id,
        kind=PutForwardKind.AMENDMENT,
        role=role,
        title=first_report.title if bill is None else bill.title,
        report_slug=get_report_slug(first_report.report_id),
        sitting_date=sitting_date,
        last_sitting_date=(
            None if last_sitting_date == sitting_date else last_sitting_date
        ),
        parliament_number=first_report.parliament_number,
        on_behalf_of=(
            None
            if is_stood_in_for
            else next(
                (
                    amendment.on_behalf_of
                    for amendment in amendments
                    if amendment.on_behalf_of is not None
                ),
                None,
            )
        ),
        extract=None,
        also_named=_get_other_people(
            [
                amendment_person
                for amendment_person in amendment_people
                if amendment_person.role == PutForwardRole.ALSO_NAMED
            ],
            lookups.membership_id_to_person,
            person.id,
        ),
        mover=first_other_mover if role == PutForwardRole.ALSO_NAMED else None,
        second_reading_mover=None,
        minister=first_other_mover if role == PutForwardRole.STAND_IN else None,
        results=_get_amendment_results_data(amendments, sprs_report_id_to_report),
        amended_by=[],
    )


def _get_amendment_rows_data(
    membership_ids: list[int],
    person: Person,
    excluded_report_ids: list[int],
    session: Session,
) -> list[PersonPutForwardData]:
    moved_amendments = CRUDAmendment(
        session
    ).get_all_by_membership_ids_excluding_report_ids(
        membership_ids, excluded_report_ids
    )
    own_amendment_people = CRUDAmendmentPerson(session).get_all_by_membership_ids(
        membership_ids
    )
    amendment_id_to_own_role = _get_amendment_id_to_own_role(
        moved_amendments, own_amendment_people
    )
    own_amendments = CRUDAmendment(session).get_all_by_ids_excluding_report_ids(
        sorted(amendment_id_to_own_role), excluded_report_ids
    )
    lookups = _get_amendment_lookups(own_amendments, excluded_report_ids, session)
    amendment_id_to_own_amendment = {
        amendment.id: amendment for amendment in own_amendments
    }
    subject_to_amendments: dict[_AmendmentSubject, list[Amendment]] = {}
    for amendment in own_amendments:
        subject_to_amendments.setdefault(
            _get_amendment_subject(
                amendment,
                lookups.sprs_report_id_to_bill_id,
                amendment_id_to_own_amendment,
            ),
            [],
        ).append(amendment)
    rows: list[PersonPutForwardData] = []
    for amendments in subject_to_amendments.values():
        own_roles = {amendment_id_to_own_role[amendment.id] for amendment in amendments}
        role = next(
            role
            for role in (
                PutForwardRole.MOVER,
                PutForwardRole.ALSO_NAMED,
                PutForwardRole.STAND_IN,
            )
            if role in own_roles
        )
        # NOTE: an amendment moved for a Minister is the Minister's, so it joins a row only when the person has no amendment of their own on that Bill
        credited_amendments = [
            amendment
            for amendment in amendments
            if role == PutForwardRole.STAND_IN
            or amendment_id_to_own_role[amendment.id] != PutForwardRole.STAND_IN
        ]
        rows.append(_get_amendment_row_data(credited_amendments, role, person, lookups))
    return rows


def _get_person_put_forward_sort_key(
    person_put_forward: PersonPutForwardData,
) -> tuple[int, str, int]:
    return (
        -person_put_forward.sitting_date.toordinal(),
        person_put_forward.report_slug,
        person_put_forward.id,
    )


def get_person_put_forward(
    person_id: int, session: Session
) -> GetPersonPutForwardResponse:
    person = _get_validated_person(person_id, session)
    membership_ids = [
        membership.id
        for membership in CRUDMembership(session).get_all_by_person_id(person.id)
    ]
    excluded_report_ids = get_taken_down_report_ids(session)
    own_put_forwards = [
        put_forward
        for put_forward in CRUDPutForward(
            session
        ).get_all_by_membership_ids_excluding_report_ids(
            membership_ids, excluded_report_ids
        )
        if put_forward.role != PutForwardRole.SECOND_READING_MOVER
    ]
    lookups = _get_lookups(own_put_forwards, excluded_report_ids, session)
    person_put_forwards = [
        person_put_forward
        for person_put_forward in (
            _get_person_put_forward_data(put_forward, person, lookups)
            for put_forward in own_put_forwards
        )
        if person_put_forward is not None
    ]
    return GetPersonPutForwardResponse(
        put_forward=sorted(
            person_put_forwards
            + _get_amendment_rows_data(
                membership_ids, person, excluded_report_ids, session
            ),
            key=_get_person_put_forward_sort_key,
        )
    )
