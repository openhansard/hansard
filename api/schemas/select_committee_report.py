from datetime import date

from pydantic import BaseModel


class SelectCommitteeReportData(BaseModel):
    parliament_report_id: int
    presentation_date: date
    pdf_url: str
