from typing import Optional

from sqlmodel import Session, col, select

from database.legislative_assembly import LegislativeAssembly


class CRUDLegislativeAssembly:
    def __init__(self, session: Session):
        self.session = session

    def get(self, election_year: int) -> Optional[LegislativeAssembly]:
        return self.session.get(LegislativeAssembly, election_year)

    def get_all(self) -> list[LegislativeAssembly]:
        statement = select(LegislativeAssembly).order_by(
            col(LegislativeAssembly.election_year)
        )
        return list(self.session.exec(statement).all())
