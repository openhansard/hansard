from datetime import date
from typing import Optional

from sqlmodel import Field, SQLModel


class RepealedActEntry(SQLModel, table=True):
    id: int = Field(primary_key=True)

    printed_title: str
    link: str
    commencement_date: Optional[date] = None
    commencement_law_number: Optional[str] = None
