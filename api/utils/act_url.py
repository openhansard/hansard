from datetime import date, datetime
from urllib.parse import quote

_SSO_URL = "https://sso.agc.gov.sg"
_SSO_ACT_PATH = "/Act/"
_SSO_ACT_URL = f"{_SSO_URL}{_SSO_ACT_PATH}"
_SSO_PATH_SEPARATOR = "/"
_NO_SAFE_CHARACTERS = ""
_SSO_REPEALED_PATH = "/Repealed/"
_SSO_DATE_LENGTH = 8
_SSO_DATE_FORMAT = "%Y%m%d"


def get_act_sso_url(sso_code: str) -> str:
    return f"{_SSO_ACT_URL}{quote(sso_code, safe=_NO_SAFE_CHARACTERS)}"


def get_repealed_act_sso_url(link: str) -> str:
    return f"{_SSO_URL}{link}"


def get_repealed_act_sso_code(link: str) -> str:
    return link.removeprefix(_SSO_ACT_PATH).split(_SSO_PATH_SEPARATOR, 1)[0]


# NOTE: hansard_api cannot read repealedactentry.repeal_date, which the scraper takes from the same eight digits
def get_repealed_act_repeal_date(link: str) -> date:
    repeal_date_text = link.split(_SSO_REPEALED_PATH, 1)[1][:_SSO_DATE_LENGTH]
    return datetime.strptime(repeal_date_text, _SSO_DATE_FORMAT).date()
