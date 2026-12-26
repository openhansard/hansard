from sqlmodel import Session, col, select

from database.division_vote import DivisionVote
from enums import DivisionVoteListSource


class CRUDDivisionVote:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_division_id(self, division_id: int) -> list[DivisionVote]:
        statement = (
            select(DivisionVote)
            .where(DivisionVote.division_id == division_id)
            .order_by(col(DivisionVote.list_source), col(DivisionVote.ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_division_ids(self, division_ids: list[int]) -> list[DivisionVote]:
        statement = (
            select(DivisionVote)
            .where(col(DivisionVote.division_id).in_(division_ids))
            .order_by(
                col(DivisionVote.division_id),
                col(DivisionVote.list_source),
                col(DivisionVote.ordinal),
            )
        )
        return list(self.session.exec(statement).all())

    def get_all_by_membership_ids(
        self, membership_ids: list[int]
    ) -> list[DivisionVote]:
        statement = (
            select(DivisionVote)
            .where(col(DivisionVote.speaker_id).in_(membership_ids))
            .order_by(
                col(DivisionVote.division_id),
                col(DivisionVote.list_source),
                col(DivisionVote.ordinal),
            )
        )
        return list(self.session.exec(statement).all())

    def get_division_ids_by_division_ids_and_list_source(
        self, division_ids: list[int], list_source: DivisionVoteListSource
    ) -> set[int]:
        statement = (
            select(DivisionVote.division_id)
            .where(col(DivisionVote.division_id).in_(division_ids))
            .where(DivisionVote.list_source == list_source)
            .distinct()
        )
        return set(self.session.exec(statement).all())
