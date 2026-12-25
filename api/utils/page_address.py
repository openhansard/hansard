from datetime import date
from typing import Optional
from urllib.parse import quote, urlencode

from pydantic import JsonValue

from utils.site_address import (
    ACT_PATH_PREFIX,
    BUDGET_PATH_PREFIX,
    MINISTRY_PATH_PREFIX,
    NO_SAFE_CHARACTERS,
    PERSON_PATH_PREFIX,
    REPORT_PATH_PREFIX,
    SITTING_PATH_PREFIX,
)

_NO_ANCHOR = ""
_FEED_FILE_NAME = "feed.xml"
_MINISTRY_FEED_TITLE_PREFIX = "Questions to "
_SPEECH_ORDINAL_PARAMETER = "s"
_SPEECH_ANCHOR_PARAMETER = "q"


def get_report_path(report_slug: str) -> str:
    return f"{REPORT_PATH_PREFIX}{quote(report_slug, safe=NO_SAFE_CHARACTERS)}"


def get_speech_path(report_slug: str, ordinal: int, anchor: str) -> str:
    report_path = get_report_path(report_slug)
    if anchor == _NO_ANCHOR:
        return f"{report_path}#s{ordinal}"
    query = urlencode(
        {_SPEECH_ORDINAL_PARAMETER: ordinal, _SPEECH_ANCHOR_PARAMETER: anchor}
    )
    return f"{report_path}?{query}"


def get_person_path(person_id: int, person_slug: str) -> str:
    return f"{PERSON_PATH_PREFIX}{person_id}-{person_slug}"


def get_person_feed_path(person_id: int) -> str:
    return f"{PERSON_PATH_PREFIX}{person_id}/{_FEED_FILE_NAME}"


def get_ministry_path(ministry_slug: str) -> str:
    return f"{MINISTRY_PATH_PREFIX}{quote(ministry_slug, safe=NO_SAFE_CHARACTERS)}"


def get_ministry_feed_path(ministry_slug: str) -> str:
    return f"{get_ministry_path(ministry_slug)}/{_FEED_FILE_NAME}"


def get_ministry_feed_title(ministry_name: str) -> str:
    return f"{_MINISTRY_FEED_TITLE_PREFIX}{ministry_name}"


def get_sitting_path(sitting_date: date) -> str:
    return f"{SITTING_PATH_PREFIX}{sitting_date.isoformat()}"


def get_sittings_feed_path() -> str:
    return f"{SITTING_PATH_PREFIX}{_FEED_FILE_NAME}"


def get_budget_head_path(financial_year: int, head_code: str) -> str:
    return f"{BUDGET_PATH_PREFIX}{financial_year}/head-{head_code.lower()}"


def get_act_path(sso_code: str) -> str:
    return f"{ACT_PATH_PREFIX}{quote(sso_code, safe=NO_SAFE_CHARACTERS)}"


def _get_node_addresses(
    node: dict[str, JsonValue], site_origin: str, report_slug: Optional[str]
) -> dict[str, str]:
    addresses: dict[str, str] = {}
    own_report_slug = node.get("report_slug")
    ordinal = node.get("ordinal")
    anchor = node.get("anchor")
    person_id = node.get("person_id")
    person_slug = node.get("person_slug")
    sso_code = node.get("sso_code")
    if isinstance(own_report_slug, str):
        addresses["report_url"] = f"{site_origin}{get_report_path(own_report_slug)}"
    if report_slug is not None and isinstance(ordinal, int) and isinstance(anchor, str):
        addresses["paragraph_url"] = (
            f"{site_origin}{get_speech_path(report_slug, ordinal, anchor)}"
        )
    if isinstance(person_id, int) and isinstance(person_slug, str):
        addresses["person_url"] = (
            f"{site_origin}{get_person_path(person_id, person_slug)}"
        )
    if isinstance(sso_code, str):
        addresses["act_url"] = f"{site_origin}{get_act_path(sso_code)}"
    return addresses


def get_json_with_page_addresses(
    node: JsonValue, site_origin: str, report_slug: Optional[str]
) -> JsonValue:
    if isinstance(node, list):
        return [
            get_json_with_page_addresses(item, site_origin, report_slug)
            for item in node
        ]
    if not isinstance(node, dict):
        return node
    own_report_slug = node.get("report_slug")
    enclosing_report_slug = (
        own_report_slug if isinstance(own_report_slug, str) else report_slug
    )
    return {
        **{
            key: get_json_with_page_addresses(value, site_origin, enclosing_report_slug)
            for key, value in node.items()
        },
        **_get_node_addresses(node, site_origin, enclosing_report_slug),
    }
