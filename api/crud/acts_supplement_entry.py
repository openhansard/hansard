from sqlmodel import Session, col, select

from database.acts_supplement_entry import ActsSupplementEntry


class CRUDActsSupplementEntry:
    def __init__(self, session: Session):
        self.session = session

    def get_all_dated_by_act_numbers(
        self, act_numbers: list[str]
    ) -> list[ActsSupplementEntry]:
        if not act_numbers:
            return []
        statement = (
            select(ActsSupplementEntry)
            .where(
                col(ActsSupplementEntry.act_number).in_(act_numbers),
                col(ActsSupplementEntry.commencement_date).is_not(None),
            )
            .order_by(col(ActsSupplementEntry.id))
        )
        return list(self.session.exec(statement).all())
