from datetime import date
from typing import Optional

from sqlalchemy import ColumnElement, func, or_
from sqlmodel import Session, col, select

from database.division import Division
from database.report import Report
from enums import DivisionListStatus


def _get_division_filters(
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    sprs_report_ids: Optional[list[str]],
    excluded_report_ids: list[int],
) -> list[ColumnElement]:
    filters = []
    if parliament_number is not None:
        filters.append(Division.parliament_number == parliament_number)
    if date_from is not None:
        filters.append(Division.sitting_date >= date_from)
    if date_to is not None:
        filters.append(Division.sitting_date <= date_to)
    if sprs_report_ids is not None:
        filters.append(col(Division.sprs_report_id).in_(sprs_report_ids))
    if excluded_report_ids:
        filters.append(
            or_(
                col(Report.id).is_(None),
                col(Report.id).not_in(excluded_report_ids),
            )
        )
    return filters


class CRUDDivision:
    def __init__(self, session: Session):
        self.session = session

    def get_by_sprs_report_ids_and_report_division_number(
        self, sprs_report_ids: list[str], report_division_number: int
    ) -> Optional[Division]:
        statement = (
            select(Division)
            .where(col(Division.sprs_report_id).in_(sprs_report_ids))
            .where(Division.report_division_number == report_division_number)
            .order_by(col(Division.id))
        )
        return self.session.exec(statement).first()

    def get_all_by_sprs_report_id_and_list_status(
        self, sprs_report_id: str, list_status: DivisionListStatus
    ) -> list[Division]:
        statement = (
            select(Division)
            .where(Division.sprs_report_id == sprs_report_id)
            .where(Division.list_status == list_status)
            .order_by(col(Division.speech_ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_sprs_report_id_to_count_by_sprs_report_ids(
        self, sprs_report_ids: list[str]
    ) -> dict[Optional[str], int]:
        statement = (
            select(Division.sprs_report_id, func.count())
            .where(col(Division.sprs_report_id).in_(sprs_report_ids))
            .group_by(col(Division.sprs_report_id))
        )
        rows = self.session.exec(statement).all()
        return {sprs_report_id: count for sprs_report_id, count in rows}

    def get_all_by_sprs_report_id(self, sprs_report_id: str) -> list[Division]:
        statement = (
            select(Division)
            .where(Division.sprs_report_id == sprs_report_id)
            .order_by(col(Division.speech_ordinal), col(Division.id))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_sprs_report_ids(self, sprs_report_ids: list[str]) -> list[Division]:
        statement = (
            select(Division)
            .where(col(Division.sprs_report_id).in_(sprs_report_ids))
            .order_by(
                col(Division.sprs_report_id),
                col(Division.speech_ordinal),
                col(Division.id),
            )
        )
        return list(self.session.exec(statement).all())

    def get_all_by_ids_excluding_report_ids(
        self, division_ids: list[int], excluded_report_ids: list[int]
    ) -> list[Division]:
        statement = (
            select(Division)
            .outerjoin(Report, col(Report.report_id) == col(Division.sprs_report_id))
            .where(
                col(Division.id).in_(division_ids),
                *_get_division_filters(None, None, None, None, excluded_report_ids),
            )
            .order_by(col(Division.sitting_date).desc(), col(Division.id))
        )
        return list(self.session.exec(statement).all())

    def get_all_report_ids(self) -> list[int]:
        statement = (
            select(Report.id)
            .join(Division, col(Division.sprs_report_id) == col(Report.report_id))
            .distinct()
        )
        return list(self.session.exec(statement).all())

    def get_all_filtered(
        self,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        sprs_report_ids: Optional[list[str]],
        excluded_report_ids: list[int],
        limit: int,
        offset: int,
    ) -> list[Division]:
        statement = (
            select(Division)
            .outerjoin(Report, col(Report.report_id) == col(Division.sprs_report_id))
            .where(
                *_get_division_filters(
                    parliament_number,
                    date_from,
                    date_to,
                    sprs_report_ids,
                    excluded_report_ids,
                )
            )
            .order_by(col(Division.sitting_date).desc(), col(Division.id))
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.exec(statement).all())

    def get_count_filtered(
        self,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        sprs_report_ids: Optional[list[str]],
        excluded_report_ids: list[int],
    ) -> int:
        statement = (
            select(func.count())
            .select_from(Division)
            .outerjoin(Report, col(Report.report_id) == col(Division.sprs_report_id))
            .where(
                *_get_division_filters(
                    parliament_number,
                    date_from,
                    date_to,
                    sprs_report_ids,
                    excluded_report_ids,
                )
            )
        )
        return self.session.exec(statement).one()
