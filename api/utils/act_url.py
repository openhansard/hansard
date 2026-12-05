from urllib.parse import quote

_SSO_URL = "https://sso.agc.gov.sg"
_SSO_ACT_URL = f"{_SSO_URL}/Act/"
_NO_SAFE_CHARACTERS = ""


def get_act_sso_url(sso_code: str) -> str:
    return f"{_SSO_ACT_URL}{quote(sso_code, safe=_NO_SAFE_CHARACTERS)}"


def get_repealed_act_sso_url(link: str) -> str:
    return f"{_SSO_URL}{link}"
