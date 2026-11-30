from sqlmodel import Session, col, select

from database.select_committee_report import SelectCommitteeReport


class CRUDSelectCommitteeReport:
    def __init__(self, session: Session):
        self.session = session

    def get_by_ids(
        self, select_committee_report_ids: list[int]
    ) -> list[SelectCommitteeReport]:
        statement = (
            select(SelectCommitteeReport)
            .where(col(SelectCommitteeReport.id).in_(select_committee_report_ids))
            .order_by(
                col(SelectCommitteeReport.presentation_date),
                col(SelectCommitteeReport.id),
            )
        )
        return list(self.session.exec(statement).all())
