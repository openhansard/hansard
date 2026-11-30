_SPRS_SELECT_COMMITTEE_DOWNLOAD_URL = (
    "https://sprs.parl.gov.sg/selectcommittee/selectcommittee/download?id="
)
_REPORT_TYPE_QUERY = "&type=report"


def get_select_committee_report_url(parliament_report_id: int) -> str:
    return f"{_SPRS_SELECT_COMMITTEE_DOWNLOAD_URL}{parliament_report_id}{_REPORT_TYPE_QUERY}"
