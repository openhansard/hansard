from sqlmodel import Session, col, select

from database.act import Act
from database.act_history_entry import ActHistoryEntry


class CRUDActHistoryEntry:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_act_id(self, act_id: int) -> list[ActHistoryEntry]:
        statement = (
            select(ActHistoryEntry)
            .where(ActHistoryEntry.act_id == act_id)
            .order_by(col(ActHistoryEntry.ordinal).desc())
        )
        return list(self.session.exec(statement).all())

    def get_all_by_bill_ids(self, bill_ids: list[int]) -> list[ActHistoryEntry]:
        statement = (
            select(ActHistoryEntry)
            .join(Act, col(Act.id) == col(ActHistoryEntry.act_id))
            .where(col(ActHistoryEntry.bill_id).in_(bill_ids))
            .order_by(col(Act.sso_code), col(ActHistoryEntry.ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_all_dated_by_bill_ids(self, bill_ids: list[int]) -> list[ActHistoryEntry]:
        if not bill_ids:
            return []
        statement = (
            select(ActHistoryEntry)
            .where(
                col(ActHistoryEntry.bill_id).in_(bill_ids),
                col(ActHistoryEntry.commencement_date).is_not(None),
            )
            .order_by(col(ActHistoryEntry.commencement_date), col(ActHistoryEntry.id))
        )
        return list(self.session.exec(statement).all())
