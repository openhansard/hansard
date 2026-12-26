from datetime import date

from sqlalchemy import ColumnElement, exists, func, true
from sqlalchemy.orm import aliased
from sqlalchemy.sql.selectable import LateralFromClause
from sqlmodel import Session, col, select
from sqlmodel.sql.expression import Select

from database.attendance import Attendance
from database.report import Report
from database.sitting import Sitting
from database.speaker import Speaker
from utils.sitting_date import SITTING_DATE_FORMAT


def _get_sitting_date() -> ColumnElement:
    return func.to_date(Sitting.sitting_date, SITTING_DATE_FORMAT)


def _get_sitting_parliament_numbers() -> LateralFromClause:
    # NOTE: equality on the sitting date, not a cast of it, so each sitting probes the report index; every report is dated midnight, and a one-day range's cost estimate set off JIT
    return (
        select(Report.parliament_number)
        .where(Report.sitting_date == _get_sitting_date())
        .distinct()
        .lateral()
    )


def _get_membership_id_and_value_in_own_parliament_statement(
    value: ColumnElement, membership_ids: list[int]
) -> Select:
    sitting_parliament_numbers = _get_sitting_parliament_numbers()
    return (
        select(Attendance.speaker_id, value)
        .select_from(Attendance)
        .join(Sitting, col(Sitting.id) == col(Attendance.sitting_id))
        .join(Speaker, col(Speaker.id) == col(Attendance.speaker_id))
        .join(
            sitting_parliament_numbers,
            sitting_parliament_numbers.c.parliament_number
            == col(Speaker.parliament_number),
        )
        .where(col(Attendance.speaker_id).in_(membership_ids))
        .group_by(col(Attendance.speaker_id))
    )


class CRUDAttendance:
    def __init__(self, session: Session):
        self.session = session

    def get_parliament_number_to_count_by_membership_ids_and_is_present(
        self, membership_ids: list[int], is_present: bool
    ) -> dict[int, int]:
        sitting_parliament_numbers = _get_sitting_parliament_numbers()
        statement = (
            select(sitting_parliament_numbers.c.parliament_number, func.count())
            .select_from(Attendance)
            .join(Sitting, Sitting.id == Attendance.sitting_id)
            .join(sitting_parliament_numbers, true())
            .where(Attendance.speaker_id.in_(membership_ids))
            .where(Attendance.is_present.is_(is_present))
            .group_by(sitting_parliament_numbers.c.parliament_number)
        )
        rows = self.session.exec(statement).all()
        return {
            parliament_number: attendance_count
            for parliament_number, attendance_count in rows
        }

    def get_membership_id_to_first_sitting_date_by_membership_ids_in_own_parliament(
        self, membership_ids: list[int]
    ) -> dict[int, date]:
        statement = _get_membership_id_and_value_in_own_parliament_statement(
            func.min(_get_sitting_date()), membership_ids
        )
        rows = self.session.exec(statement).all()
        return {
            membership_id: first_sitting_date
            for membership_id, first_sitting_date in rows
        }

    def get_membership_id_to_last_sitting_date_by_membership_ids_in_own_parliament(
        self, membership_ids: list[int]
    ) -> dict[int, date]:
        statement = _get_membership_id_and_value_in_own_parliament_statement(
            func.max(_get_sitting_date()), membership_ids
        )
        rows = self.session.exec(statement).all()
        return {
            membership_id: last_sitting_date
            for membership_id, last_sitting_date in rows
        }

    def get_membership_id_to_count_by_membership_ids_and_is_present_in_own_parliament(
        self, membership_ids: list[int], is_present: bool
    ) -> dict[int, int]:
        statement = _get_membership_id_and_value_in_own_parliament_statement(
            func.count(), membership_ids
        ).where(col(Attendance.is_present).is_(is_present))
        rows = self.session.exec(statement).all()
        return {
            membership_id: attendance_count for membership_id, attendance_count in rows
        }

    def get_membership_id_to_last_sitting_date_by_membership_ids_and_is_present_before_sitting_date(
        self, membership_ids: list[int], is_present: bool, sitting_date: date
    ) -> dict[int, date]:
        statement = (
            select(Attendance.speaker_id, func.max(_get_sitting_date()))
            .join(Sitting, col(Sitting.id) == col(Attendance.sitting_id))
            .where(col(Attendance.speaker_id).in_(membership_ids))
            .where(col(Attendance.is_present).is_(is_present))
            .where(_get_sitting_date() < sitting_date)
            .group_by(col(Attendance.speaker_id))
        )
        rows = self.session.exec(statement).all()
        return {
            membership_id: last_sitting_date
            for membership_id, last_sitting_date in rows
            if membership_id is not None
        }

    def get_all_by_sitting_id(self, sitting_id: int) -> list[Attendance]:
        statement = (
            select(Attendance)
            .where(Attendance.sitting_id == sitting_id)
            .order_by(Attendance.is_present.desc(), Attendance.speaker_name)
        )
        return list(self.session.exec(statement).all())

    def get_all_by_sitting_ids(self, sitting_ids: list[int]) -> list[Attendance]:
        statement = select(Attendance).where(
            col(Attendance.sitting_id).in_(sitting_ids)
        )
        return list(self.session.exec(statement).all())

    def get_all_membership_ids_by_location_name(self, location_name: str) -> list[int]:
        statement = (
            select(Attendance.speaker_id)
            .where(Attendance.location_name == location_name)
            .distinct()
        )
        return [
            membership_id
            for membership_id in self.session.exec(statement).all()
            if membership_id is not None
        ]

    def get_all_membership_ids_by_membership_ids_and_sitting_date_before(
        self, membership_ids: list[int], sitting_date: date
    ) -> list[int]:
        statement = (
            select(Attendance.speaker_id)
            .join(Sitting, col(Sitting.id) == col(Attendance.sitting_id))
            .where(col(Attendance.speaker_id).in_(membership_ids))
            .where(_get_sitting_date() < sitting_date)
            .distinct()
        )
        return [
            membership_id
            for membership_id in self.session.exec(statement).all()
            if membership_id is not None
        ]

    def get_membership_id_to_location_names_by_membership_ids(
        self, membership_ids: list[int]
    ) -> dict[int, list[str]]:
        statement = (
            select(Attendance.speaker_id, Attendance.location_name)
            .where(Attendance.speaker_id.in_(membership_ids))
            .where(Attendance.location_name.is_not(None))
            .distinct()
            .order_by(Attendance.speaker_id, Attendance.location_name)
        )
        rows = self.session.exec(statement).all()
        membership_id_to_location_names: dict[int, list[str]] = {}
        for membership_id, location_name in rows:
            membership_id_to_location_names.setdefault(membership_id, []).append(
                location_name
            )
        return membership_id_to_location_names

    def get_all_by_membership_ids_and_sitting_date_before(
        self, membership_ids: list[int], sitting_date: date
    ) -> list[Attendance]:
        statement = (
            select(Attendance)
            .join(Sitting, col(Sitting.id) == col(Attendance.sitting_id))
            .where(col(Attendance.speaker_id).in_(membership_ids))
            .where(_get_sitting_date() < sitting_date)
            .order_by(_get_sitting_date(), col(Attendance.id))
        )
        return list(self.session.exec(statement).all())

    def get_sitting_id_to_sitting_date_by_membership_ids_and_sitting_date_before(
        self, membership_ids: list[int], sitting_date: date
    ) -> dict[int, date]:
        statement = (
            select(Sitting.id, _get_sitting_date())
            .join(Attendance, col(Attendance.sitting_id) == col(Sitting.id))
            .where(col(Attendance.speaker_id).in_(membership_ids))
            .where(_get_sitting_date() < sitting_date)
            .distinct()
        )
        rows = self.session.exec(statement).all()
        return {
            sitting_id: attendance_sitting_date
            for sitting_id, attendance_sitting_date in rows
        }

    def get_membership_id_to_location_names_by_membership_ids_in_own_parliament(
        self, membership_ids: list[int]
    ) -> dict[int, list[str]]:
        statement = (
            _get_membership_id_and_value_in_own_parliament_statement(
                col(Attendance.location_name).label("location_name"), membership_ids
            )
            .where(col(Attendance.location_name).is_not(None))
            .group_by(col(Attendance.location_name))
            .order_by(col(Attendance.speaker_id), col(Attendance.location_name))
        )
        rows = self.session.exec(statement).all()
        membership_id_to_location_names: dict[int, list[str]] = {}
        for membership_id, location_name in rows:
            membership_id_to_location_names.setdefault(membership_id, []).append(
                location_name
            )
        return membership_id_to_location_names

    def get_membership_id_to_location_name_by_sitting_date(
        self, sitting_date_text: str
    ) -> dict[int, str]:
        statement = (
            select(Attendance.speaker_id, Attendance.location_name)
            .join(Sitting, col(Sitting.id) == col(Attendance.sitting_id))
            .where(Sitting.sitting_date == sitting_date_text)
        )
        rows = self.session.exec(statement).all()
        return {
            membership_id: location_name
            for membership_id, location_name in rows
            if membership_id is not None and location_name is not None
        }

    def get_sitting_date_and_membership_id_to_location_name_by_sitting_dates(
        self, sitting_date_texts: list[str]
    ) -> dict[tuple[str, int], str]:
        statement = (
            select(
                Sitting.sitting_date, Attendance.speaker_id, Attendance.location_name
            )
            .join(Sitting, col(Sitting.id) == col(Attendance.sitting_id))
            .where(col(Sitting.sitting_date).in_(sitting_date_texts))
        )
        rows = self.session.exec(statement).all()
        return {
            (sitting_date_text, membership_id): location_name
            for sitting_date_text, membership_id, location_name in rows
            if sitting_date_text is not None
            and membership_id is not None
            and location_name is not None
        }

    def get_all_membership_ids_at_max_sitting_date(self) -> list[int]:
        sitting_attendance = aliased(Attendance)
        max_sitting_id = (
            select(Sitting.id)
            .where(
                exists().where(col(sitting_attendance.sitting_id) == col(Sitting.id))
            )
            .order_by(_get_sitting_date().desc())
            .limit(1)
            .scalar_subquery()
        )
        statement = select(Attendance.speaker_id).where(
            col(Attendance.sitting_id) == max_sitting_id
        )
        return [
            membership_id
            for membership_id in self.session.exec(statement).all()
            if membership_id is not None
        ]
