from sqlmodel import Field, SQLModel


class RepealedActEntry(SQLModel, table=True):
    id: int = Field(primary_key=True)

    printed_title: str
    link: str
