from typing import Optional

from sqlalchemy import literal
from sqlmodel import Session, select

from database.attendance import Attendance
from database.speaker import Speaker
from utils.like_pattern import escape_like_pattern
from utils.location_name import get_folded_location_name


class CRUDMembership:
    def __init__(self, session: Session):
        self.session = session

    def get(self, membership_id: int) -> Optional[Speaker]:
        return self.session.get(Speaker, membership_id)

    def get_by_ids(self, membership_ids: list[int]) -> list[Speaker]:
        statement = select(Speaker).where(Speaker.id.in_(membership_ids))
        return list(self.session.exec(statement).all())

    def get_all_by_person_id(self, person_id: int) -> list[Speaker]:
        statement = (
            select(Speaker)
            .where(Speaker.person_id == person_id)
            .order_by(Speaker.parliament_number)
        )
        return list(self.session.exec(statement).all())

    def get_all_by_person_ids(self, person_ids: list[int]) -> list[Speaker]:
        statement = (
            select(Speaker)
            .where(Speaker.person_id.in_(person_ids))
            .order_by(Speaker.person_id, Speaker.parliament_number)
        )
        return list(self.session.exec(statement).all())

    def get_all_by_location_name(self, location_name: str) -> list[Speaker]:
        # NOTE: materialized, so the seat name is folded once for each distinct name instead of once for each attendance row
        attendance_location_names = (
            select(Attendance.location_name)
            .distinct()
            .cte("attendance_location_name")
            .prefix_with("MATERIALIZED")
        )
        matching_location_names = select(
            attendance_location_names.c.location_name
        ).where(
            get_folded_location_name(attendance_location_names.c.location_name)
            == get_folded_location_name(literal(location_name))
        )
        membership_ids_at_location = select(Attendance.speaker_id).where(
            Attendance.location_name.in_(matching_location_names)
        )
        statement = select(Speaker).where(Speaker.id.in_(membership_ids_at_location))
        return list(self.session.exec(statement).all())

    def get_all_filtered(
        self,
        parliament_number: Optional[int],
        is_legislative_assembly: Optional[bool],
        party: Optional[str],
        location_name: Optional[str],
    ) -> list[Speaker]:
        filters = []
        if parliament_number is not None:
            filters.append(Speaker.parliament_number == parliament_number)
        if is_legislative_assembly is not None:
            filters.append(Speaker.is_legislative_assembly == is_legislative_assembly)
        if party is not None:
            filters.append(Speaker.party == party)
        if location_name is not None:
            membership_ids_at_location = select(Attendance.speaker_id).where(
                Attendance.location_name.ilike(
                    f"%{escape_like_pattern(location_name)}%", escape="\\"
                )
            )
            filters.append(Speaker.id.in_(membership_ids_at_location))
        statement = select(Speaker).where(*filters)
        return list(self.session.exec(statement).all())
