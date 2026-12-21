from datetime import date
from typing import Optional

from sqlmodel import Field, SQLModel


class ActsSupplementEntry(SQLModel, table=True):
    id: int = Field(primary_key=True)

    printed_title: str
    printed_number: str
    act_number: str
    commencement_date: Optional[date] = None
