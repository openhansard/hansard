from typing import Optional

from schemas.report import GetReportResponse


class GetReportPageResponse(GetReportResponse):
    paragraph_total: int
    next_first_ordinal: Optional[int]
