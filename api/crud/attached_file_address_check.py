from sqlalchemy.dialects.postgresql import distinct_on
from sqlmodel import Session, col, select

from database.attached_file_address_check import AttachedFileAddressCheck


class CRUDAttachedFileAddressCheck:
    def __init__(self, session: Session):
        self.session = session

    def get_all_latest_by_download_values(
        self, download_values: list[str]
    ) -> list[AttachedFileAddressCheck]:
        statement = (
            select(AttachedFileAddressCheck)
            .where(col(AttachedFileAddressCheck.download_value).in_(download_values))
            .ext(distinct_on(col(AttachedFileAddressCheck.download_value)))
            .order_by(
                col(AttachedFileAddressCheck.download_value),
                col(AttachedFileAddressCheck.checked_at).desc(),
            )
        )
        return list(self.session.exec(statement).all())
