from sqlmodel import Session, col, select

from database.ministry_see_also import MinistrySeeAlso


class CRUDMinistrySeeAlso:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self) -> list[MinistrySeeAlso]:
        statement = select(MinistrySeeAlso).order_by(
            col(MinistrySeeAlso.ministry_id), col(MinistrySeeAlso.see_also_ministry_id)
        )
        return list(self.session.exec(statement).all())
