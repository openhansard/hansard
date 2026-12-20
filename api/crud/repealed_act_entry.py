from sqlmodel import Session, col, select

from database.repealed_act_entry import RepealedActEntry


class CRUDRepealedActEntry:
    def __init__(self, session: Session):
        self.session = session

    def get_by_ids(self, repealed_act_entry_ids: list[int]) -> list[RepealedActEntry]:
        statement = select(RepealedActEntry).where(
            col(RepealedActEntry.id).in_(repealed_act_entry_ids)
        )
        return list(self.session.exec(statement).all())

    def get_all(self) -> list[RepealedActEntry]:
        statement = select(RepealedActEntry).order_by(col(RepealedActEntry.id))
        return list(self.session.exec(statement).all())
