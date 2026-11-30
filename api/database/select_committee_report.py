from datetime import date

from sqlmodel import Field, SQLModel


class SelectCommitteeReport(SQLModel, table=True):
    __tablename__ = "select_committee_report"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    parliament_report_id: int
    presentation_date: date
