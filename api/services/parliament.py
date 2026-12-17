from typing import Optional

from sqlmodel import Session

from crud.legislative_assembly import CRUDLegislativeAssembly
from crud.report import CRUDReport
from exceptions.parliament import ParliamentNotFoundException
from middleware.takedown import get_taken_down_report_ids
from schemas.parliament import (
    GetAllParliamentsResponse,
    LegislativeAssemblyData,
    ParliamentData,
)

# NOTE: replaced whole and never mutated, so a request thread never reads a half-written answer
_cached_all_parliaments: Optional[GetAllParliamentsResponse] = None


def _get_legislative_assembly_datas(
    taken_down_report_ids: list[int], session: Session
) -> list[LegislativeAssemblyData]:
    return [
        LegislativeAssemblyData(
            election_year=legislative_assembly.election_year,
            polling_day=legislative_assembly.polling_day,
            first_sitting_date=legislative_assembly.first_sitting_date,
            last_sitting_date=legislative_assembly.last_sitting_date,
            sitting_count=CRUDReport(
                session
            ).get_sitting_count_by_sitting_date_from_and_sitting_date_to(
                legislative_assembly.first_sitting_date,
                legislative_assembly.last_sitting_date,
            ),
            report_count=CRUDReport(
                session
            ).get_report_count_by_sitting_date_from_and_sitting_date_to_excluding_ids(
                legislative_assembly.first_sitting_date,
                legislative_assembly.last_sitting_date,
                taken_down_report_ids,
            ),
            text_report_count=CRUDReport(
                session
            ).get_text_report_count_by_sitting_date_from_and_sitting_date_to_excluding_ids(
                legislative_assembly.first_sitting_date,
                legislative_assembly.last_sitting_date,
                taken_down_report_ids,
            ),
        )
        for legislative_assembly in CRUDLegislativeAssembly(session).get_all()
    ]


def _get_uncached_all_parliaments(session: Session) -> GetAllParliamentsResponse:
    taken_down_report_ids = get_taken_down_report_ids(session)
    parliament_number_to_sitting_count = CRUDReport(
        session
    ).get_parliament_number_to_sitting_count()
    parliament_number_to_report_count = CRUDReport(
        session
    ).get_parliament_number_to_report_count_excluding_ids(taken_down_report_ids)
    parliament_number_to_text_report_count = CRUDReport(
        session
    ).get_parliament_number_to_text_report_count_excluding_ids(taken_down_report_ids)
    parliament_number_to_first_sitting_date = CRUDReport(
        session
    ).get_parliament_number_to_first_sitting_date()
    parliament_number_to_last_sitting_date = CRUDReport(
        session
    ).get_parliament_number_to_last_sitting_date()
    return GetAllParliamentsResponse(
        parliaments=[
            ParliamentData(
                parliament_number=parliament_number,
                sitting_count=parliament_number_to_sitting_count[parliament_number],
                report_count=parliament_number_to_report_count[parliament_number],
                text_report_count=parliament_number_to_text_report_count[
                    parliament_number
                ],
                first_sitting_date=parliament_number_to_first_sitting_date[
                    parliament_number
                ].date(),
                last_sitting_date=parliament_number_to_last_sitting_date[
                    parliament_number
                ].date(),
            )
            for parliament_number in sorted(parliament_number_to_report_count)
        ],
        legislative_assemblies=_get_legislative_assembly_datas(
            taken_down_report_ids, session
        ),
    )


def fill_all_parliaments_cache(session: Session) -> None:
    global _cached_all_parliaments
    _cached_all_parliaments = _get_uncached_all_parliaments(session)


def get_all_parliaments(session: Session) -> GetAllParliamentsResponse:
    global _cached_all_parliaments
    cached_all_parliaments = _cached_all_parliaments
    if cached_all_parliaments is not None:
        return cached_all_parliaments
    uncached_all_parliaments = _get_uncached_all_parliaments(session)
    _cached_all_parliaments = uncached_all_parliaments
    return uncached_all_parliaments


def validate_parliament_exists(parliament_number: int, session: Session) -> None:
    parliament_numbers = {
        parliament.parliament_number
        for parliament in get_all_parliaments(session).parliaments
    }
    if parliament_number not in parliament_numbers:
        raise ParliamentNotFoundException
