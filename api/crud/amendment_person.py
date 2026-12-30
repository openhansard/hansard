from sqlmodel import Session, col, select

from database.amendment_person import AmendmentPerson


class CRUDAmendmentPerson:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_membership_ids(
        self, membership_ids: list[int]
    ) -> list[AmendmentPerson]:
        statement = (
            select(AmendmentPerson)
            .where(col(AmendmentPerson.speaker_id).in_(membership_ids))
            .order_by(col(AmendmentPerson.id))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_amendment_ids(
        self, amendment_ids: list[int]
    ) -> list[AmendmentPerson]:
        statement = (
            select(AmendmentPerson)
            .where(col(AmendmentPerson.amendment_id).in_(amendment_ids))
            .order_by(col(AmendmentPerson.id))
        )
        return list(self.session.exec(statement).all())
