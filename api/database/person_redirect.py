from sqlmodel import Field, SQLModel


class PersonRedirect(SQLModel, table=True):
    __tablename__ = "person_redirect"  # type: ignore[assignment]

    old_person_id: int = Field(primary_key=True)

    person_id: int
