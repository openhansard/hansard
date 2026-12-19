import json
import re
from datetime import date
from html import escape
from typing import Any, Optional
from urllib.parse import quote, unquote

from utils.atom_feed import ATOM_MEDIA_TYPE
from utils.page_address import (
    get_ministry_feed_path,
    get_person_feed_path,
    get_sittings_feed_path,
)
from utils.site_address import (
    MINISTRY_PATH_PREFIX,
    PERSON_PATH_PREFIX,
    QUERY_SEPARATOR,
    REPORT_PATH_PREFIX,
    SITE_NAME,
    SITTING_PATH_PREFIX,
    URL_SEPARATOR,
)
from utils.sitting_date import get_sitting_date_label

_TITLE_SEPARATOR = " · "
_MAX_PAGE_TITLE_WITH_SUFFIX_LENGTH = 70
_TWITTER_CARD = "summary"
_TAG_SEPARATOR = "\n    "
_PREVIEW_TAGS_START = "<!--preview-tags-->"
_PREVIEW_TAGS_END = "<!--/preview-tags-->"
_NO_MARKER = ""
_HOME_PATH = "/"
_NO_STRUCTURED_DATA = ""
_SCHEMA_CONTEXT = "https://schema.org"
_ARTICLE_TYPE = "Article"
_BREADCRUMB_LIST_TYPE = "BreadcrumbList"
_LIST_ITEM_TYPE = "ListItem"
_ORGANIZATION_TYPE = "Organization"
_PERSON_TYPE = "Person"
_WEBSITE_TYPE = "WebSite"
_NO_PERSON_NAME = ""
_PERSON_SLUG_SEPARATOR = "-"
_HOME_BREADCRUMB_NAME = "Home"
_STRUCTURED_DATA_SCRIPT_START = '<script type="application/ld+json">'
_STRUCTURED_DATA_SCRIPT_END = "</script>"
_SCRIPT_TAG_OPENER = "<"
_ESCAPED_SCRIPT_TAG_OPENER = "\\u003c"
_NO_PRELOAD = ""
_NO_FEED_LINK = ""
_NO_FEED_TITLE = ""
_SITTINGS_PAGE_PATH = "/sittings"
_SITTINGS_FEED_TITLE = "Sittings"
_REPORT_PAGE_PATH = re.compile(r"^/reports/([^/]+)$")
# NOTE: /api because website.py mounts the API there, and app/src/api/client.ts puts the same base in front of every path
_API_PATH_PREFIX = "/api"
# NOTE: the characters encodeURIComponent in app/src/api/reports/getReport.ts leaves as they are, besides letters, digits and "-_.~" which quote already keeps
_URI_COMPONENT_SAFE_CHARACTERS = "!*'()"


def get_page_title(title: str) -> str:
    if title.startswith(SITE_NAME):
        return title
    title_with_suffix = f"{title}{_TITLE_SEPARATOR}{SITE_NAME}"
    if len(title_with_suffix) > _MAX_PAGE_TITLE_WITH_SUFFIX_LENGTH:
        return title
    return title_with_suffix


def _get_structured_data_script_html(structured_data: dict[str, Any]) -> str:
    structured_data_json = json.dumps(structured_data).replace(
        _SCRIPT_TAG_OPENER, _ESCAPED_SCRIPT_TAG_OPENER
    )
    return f"{_STRUCTURED_DATA_SCRIPT_START}{structured_data_json}{_STRUCTURED_DATA_SCRIPT_END}"


def _get_report_structured_data(
    origin: str, path: str, report_title: str, sitting_date: date
) -> dict[str, Any]:
    return {
        "@context": _SCHEMA_CONTEXT,
        "@graph": [
            {
                "@type": _ARTICLE_TYPE,
                "headline": report_title,
                "datePublished": sitting_date.isoformat(),
                "url": f"{origin}{path.partition(QUERY_SEPARATOR)[0]}",
                "publisher": {
                    "@type": _ORGANIZATION_TYPE,
                    "name": SITE_NAME,
                    "url": f"{origin}{_HOME_PATH}",
                },
            },
            {
                "@type": _BREADCRUMB_LIST_TYPE,
                "itemListElement": [
                    {
                        "@type": _LIST_ITEM_TYPE,
                        "position": 1,
                        "name": _HOME_BREADCRUMB_NAME,
                        "item": f"{origin}{_HOME_PATH}",
                    },
                    {
                        "@type": _LIST_ITEM_TYPE,
                        "position": 2,
                        "name": get_sitting_date_label(sitting_date),
                        "item": f"{origin}{SITTING_PATH_PREFIX}{sitting_date.isoformat()}",
                    },
                    {
                        "@type": _LIST_ITEM_TYPE,
                        "position": 3,
                        "name": report_title,
                    },
                ],
            },
        ],
    }


def get_structured_data_html(
    site_url: str,
    path: str,
    report_title: str,
    sitting_date: Optional[date],
    person_name: str,
) -> str:
    origin = site_url.rstrip(URL_SEPARATOR)
    if sitting_date is not None:
        return _get_structured_data_script_html(
            _get_report_structured_data(origin, path, report_title, sitting_date)
        )
    if path == _HOME_PATH:
        return _get_structured_data_script_html(
            {
                "@context": _SCHEMA_CONTEXT,
                "@type": _WEBSITE_TYPE,
                "name": SITE_NAME,
                "url": f"{origin}{_HOME_PATH}",
            }
        )
    if person_name != _NO_PERSON_NAME:
        return _get_structured_data_script_html(
            {
                "@context": _SCHEMA_CONTEXT,
                "@type": _PERSON_TYPE,
                "name": person_name,
                "url": f"{origin}{path}",
            }
        )
    return _NO_STRUCTURED_DATA


def _get_feed_link_tag_html(site_url: str, feed_path: str, title: str) -> str:
    href = f"{site_url.rstrip(URL_SEPARATOR)}{feed_path}"
    return f'<link rel="alternate" type="{ATOM_MEDIA_TYPE}" title="{escape(get_page_title(title))}" href="{escape(href)}" />'


# NOTE: only a person page names a person, and its path is /people/{id}-{slug}; only a ministry page held today with questions carries a feed title, and its path is /ministries/{slug}; a reader app given the page address finds the feed from this tag
def get_feed_link_html(
    site_url: str, path: str, person_name: str, ministry_feed_title: str
) -> str:
    if path == _SITTINGS_PAGE_PATH:
        return _get_feed_link_tag_html(
            site_url, get_sittings_feed_path(), _SITTINGS_FEED_TITLE
        )
    if ministry_feed_title != _NO_FEED_TITLE:
        return _get_feed_link_tag_html(
            site_url,
            get_ministry_feed_path(unquote(path.removeprefix(MINISTRY_PATH_PREFIX))),
            ministry_feed_title,
        )
    if person_name == _NO_PERSON_NAME:
        return _NO_FEED_LINK
    person_id_text, _, _ = path.removeprefix(PERSON_PATH_PREFIX).partition(
        _PERSON_SLUG_SEPARATOR
    )
    return _get_feed_link_tag_html(
        site_url, get_person_feed_path(int(person_id_text)), person_name
    )


# NOTE: the browser reuses a preload only if its URL, request mode and credentials match the app's own fetch. The app calls fetch() with the default mode (cors) and credentials (same-origin), which is what as="fetch" with crossorigin="anonymous" asks for, and it sends no headers on a GET
def get_report_data_preload_html(page_path: str) -> str:
    report_match = _REPORT_PAGE_PATH.match(page_path)
    if report_match is None:
        return _NO_PRELOAD
    report_slug = quote(report_match.group(1), safe=_URI_COMPONENT_SAFE_CHARACTERS)
    href = f"{_API_PATH_PREFIX}{REPORT_PATH_PREFIX}{report_slug}"
    return f'<link rel="preload" href="{escape(href)}" as="fetch" crossorigin="anonymous" />'


def get_preview_tags_html(
    title: str,
    description: str,
    preview_type: str,
    url: Optional[str],
    structured_data_html: str,
    report_data_preload_html: str,
    feed_link_html: str,
) -> str:
    tags = [
        f"<title>{escape(get_page_title(title))}</title>",
        f'<meta name="description" content="{escape(description)}" />',
        f'<meta property="og:title" content="{escape(title)}" />',
        f'<meta property="og:description" content="{escape(description)}" />',
        f'<meta property="og:type" content="{escape(preview_type)}" />',
        f'<meta property="og:site_name" content="{SITE_NAME}" />',
        f'<meta name="twitter:card" content="{_TWITTER_CARD}" />',
    ]
    url_tags = (
        []
        if url is None
        else [
            f'<meta property="og:url" content="{escape(url)}" />',
            f'<link rel="canonical" href="{escape(url.partition(QUERY_SEPARATOR)[0])}" />',
        ]
    )
    structured_data_tags = (
        [] if structured_data_html == _NO_STRUCTURED_DATA else [structured_data_html]
    )
    preload_tags = (
        [] if report_data_preload_html == _NO_PRELOAD else [report_data_preload_html]
    )
    feed_link_tags = [] if feed_link_html == _NO_FEED_LINK else [feed_link_html]
    return _TAG_SEPARATOR.join(
        [*tags, *url_tags, *feed_link_tags, *structured_data_tags, *preload_tags]
    )


def get_index_html_with_preview_tags(index_html: str, preview_tags_html: str) -> str:
    head, start_marker, rest = index_html.partition(_PREVIEW_TAGS_START)
    if start_marker == _NO_MARKER:
        return index_html
    _, end_marker, tail = rest.partition(_PREVIEW_TAGS_END)
    if end_marker == _NO_MARKER:
        return index_html
    return f"{head}{preview_tags_html}{tail}"
