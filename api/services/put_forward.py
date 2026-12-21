from dataclasses import dataclass
from typing import Optional

from sqlmodel import Session

from crud.bill import CRUDBill
from crud.bill_report import CRUDBillReport
from crud.membership import CRUDMembership
from crud.person import CRUDPerson
from crud.put_forward import CRUDPutForward
from crud.report import CRUDReport
from database.bill import Bill
from database.person import Person
from database.put_forward import PutForward
from database.report import Report
from enums import PutForwardKind, PutForwardRole
from exceptions.person import PersonNotFoundException
from middleware.takedown import get_taken_down_report_ids
from schemas.put_forward import (
    GetPersonPutForwardResponse,
    PersonPutForwardData,
    PutForwardPersonData,
)
from utils.person_slug import get_person_slug
from utils.report_slug import get_report_slug

_Line = tuple[str, PutForwardKind, int]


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
    put_forwards: list[PutForward], session: Session
) -> dict[int, Person]:
    memberships = CRUDMembership(session).get_by_ids(
        sorted(
            {
                put_forward.speaker_id
                for put_forward in put_forwards
                if put_forward.speaker_id is not None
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
    put_forwards: list[PutForward],
    membership_id_to_person: dict[int, Person],
    own_person_id: int,
) -> list[PutForwardPersonData]:
    person_id_to_person_data: dict[int, PutForwardPersonData] = {}
    for put_forward in put_forwards:
        if put_forward.speaker_id is None:
            continue
        person = membership_id_to_person.get(put_forward.speaker_id)
        if person is not None and person.id != own_person_id:
            person_id_to_person_data.setdefault(person.id, _get_person_data(person))
    return list(person_id_to_person_data.values())


def _get_first_other_person(
    put_forwards: list[PutForward],
    membership_id_to_person: dict[int, Person],
    own_person_id: int,
) -> Optional[PutForwardPersonData]:
    other_people = _get_other_people(
        put_forwards, membership_id_to_person, own_person_id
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
        membership_id_to_person=_get_membership_id_to_person(
            line_put_forwards
            + [
                second_reading_put_forward
                for second_reading_put_forwards in bill_id_to_second_reading_put_forwards.values()
                for second_reading_put_forward in second_reading_put_forwards
            ],
            session,
        ),
    )


def _get_put_forwards_with_role(
    put_forwards: list[PutForward], role: PutForwardRole
) -> list[PutForward]:
    return [put_forward for put_forward in put_forwards if put_forward.role == role]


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
    return PersonPutForwardData(
        id=put_forward.id,
        kind=put_forward.kind,
        role=put_forward.role,
        title=report.title if bill is None else bill.title,
        report_slug=get_report_slug(report.report_id),
        sitting_date=report.sitting_date.date(),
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
    )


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
        put_forward=sorted(person_put_forwards, key=_get_person_put_forward_sort_key)
    )
