from sqlmodel import Field, SQLModel


class SelectCommitteeReportBill(SQLModel, table=True):
    __tablename__ = "select_committee_report_bill"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    select_committee_report_id: int
    bill_id: int
