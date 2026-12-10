from sqlmodel import Session, col, select

from database.ministry import Ministry


class CRUDMinistry:
    def __init__(self, session: Session):
        self.session = session

    def get_by_ids(self, ministry_ids: list[int]) -> list[Ministry]:
        statement = select(Ministry).where(col(Ministry.id).in_(ministry_ids))
        return list(self.session.exec(statement).all())

    def get_all(self) -> list[Ministry]:
        statement = select(Ministry).order_by(col(Ministry.name), col(Ministry.id))
        return list(self.session.exec(statement).all())
