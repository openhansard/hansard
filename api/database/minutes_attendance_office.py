from typing import Optional

from sqlmodel import Field, SQLModel


class MinutesAttendanceOffice(SQLModel, table=True):
    __tablename__ = "minutes_attendance_office"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    office_printed: str
    minutes_id: int
    speaker_id: Optional[int]
