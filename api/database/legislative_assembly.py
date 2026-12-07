from datetime import date

from sqlmodel import Field, SQLModel


class LegislativeAssembly(SQLModel, table=True):
    __tablename__ = "legislative_assembly"  # type: ignore[assignment]

    election_year: int = Field(primary_key=True)
    polling_day: date
    first_sitting_date: date
    last_sitting_date: date
