from sqlalchemy import or_
from sqlmodel import Session, col, select

from database.report_link import ReportLink
from enums import ReportLinkType


class CRUDReportLink:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_source_report_ids(self, report_ids: list[str]) -> list[ReportLink]:
        statement = (
            select(ReportLink)
            .where(col(ReportLink.source_report_id).in_(report_ids))
            .order_by(col(ReportLink.id))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_source_report_ids_and_link_type(
        self, report_ids: list[str], link_type: ReportLinkType
    ) -> list[ReportLink]:
        statement = (
            select(ReportLink)
            .where(col(ReportLink.source_report_id).in_(report_ids))
            .where(ReportLink.link_type == link_type)
            .order_by(col(ReportLink.id))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_target_report_ids_and_link_type(
        self, report_ids: list[str], link_type: ReportLinkType
    ) -> list[ReportLink]:
        statement = (
            select(ReportLink)
            .where(col(ReportLink.target_report_id).in_(report_ids))
            .where(ReportLink.link_type == link_type)
            .order_by(col(ReportLink.id))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_source_or_target_report_ids_and_link_type(
        self, report_ids: list[str], link_type: ReportLinkType
    ) -> list[ReportLink]:
        statement = (
            select(ReportLink)
            .where(
                or_(
                    col(ReportLink.source_report_id).in_(report_ids),
                    col(ReportLink.target_report_id).in_(report_ids),
                )
            )
            .where(ReportLink.link_type == link_type)
            .order_by(col(ReportLink.id))
        )
        return list(self.session.exec(statement).all())
