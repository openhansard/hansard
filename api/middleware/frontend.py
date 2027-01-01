import logging
from pathlib import Path
from typing import Optional

from fastapi import Response, status
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import DataError, DBAPIError, SQLAlchemyError
from sqlalchemy.exc import TimeoutError as ConnectionTimeoutError
from sqlmodel import Session
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import RedirectResponse
from starlette.types import Scope

from database.engine import engine, hold_connection_slot
from middleware.page_text import get_index_html_with_page_text, get_page_text_html
from middleware.person_redirect import get_old_person_address_url
from middleware.report_redirect import get_old_report_address_url
from schemas.preview import PreviewData
from services import preview as preview_service
from services import preview_fetch as preview_fetch_service
from utils.crawler import is_crawler_user_agent
from utils.preview_bot import get_preview_bot_name
from utils.preview_tags import (
    get_feed_link_html,
    get_index_html_with_preview_tags,
    get_preview_tags_html,
    get_report_data_preload_html,
    get_structured_data_html,
)
from utils.site_address import URL_SEPARATOR

_INDEX_FILE = "index.html"
_ASSETS_PATH_PREFIX = "assets/"
_CACHE_CONTROL_HEADER = "Cache-Control"
# NOTE: Vite puts a hash of each file's contents in the name of every file under assets/, so a new build gets new names and a stored copy is never stale. The page itself keeps its name across builds, so browsers and Cloudflare check it again on each visit and a release shows at once
_ASSET_CACHE_CONTROL = "public, max-age=31536000, immutable"
_INDEX_CACHE_CONTROL = "no-cache"
_FAVICON_PATH = "favicon.svg"
# NOTE: the favicon keeps its name across builds, so it is stored for a day rather than a year; with no header the platform marks it private and Cloudflare sends every fetch to the origin
_FAVICON_CACHE_CONTROL = "public, max-age=86400"
_DIRECTORY_INDEX_PATH = "."
_PATH_KEY = "path"
_SPEECH_ORDINAL_PARAMETER = "s"
_SPEECH_ANCHOR_PARAMETER = "q"
_USER_AGENT_HEADER = "User-Agent"
_VARY_HEADER = "Vary"
_FETCH_DESTINATION_HEADER = "Sec-Fetch-Dest"
_VARY_VALUE = f"{_FETCH_DESTINATION_HEADER}, {_USER_AGENT_HEADER}"
_DOCUMENT_DESTINATION = "document"
_NO_PAGE_TEXT = ""
_NO_STRUCTURED_DATA = ""
_NO_PRELOAD = ""
_NO_FEED_LINK = ""
_NO_DRIVER_MESSAGE = ""

logger = logging.getLogger(__name__)


def _get_page_preview(
    path: str, speech_ordinal_text: Optional[str], speech_anchor_text: Optional[str]
) -> PreviewData:
    try:
        with Session(engine) as session:
            return preview_service.get_preview(
                path, speech_ordinal_text, speech_anchor_text, session
            )
    except DataError:
        return preview_service.get_not_found_preview()
    except ValueError:
        return preview_service.get_not_found_preview()


def _get_preview_url(site_url: Optional[str], path: str) -> Optional[str]:
    if site_url is None:
        return None
    return f"{site_url.rstrip(URL_SEPARATOR)}{path}"


# NOTE: a report is the only page whose preview carries a sitting date. The page asks for the plain report only while the address has no s or q; with either, the app's request carries a query string whose form depends on how it parses them, and a preload that differs from the request is downloaded for nothing
def _get_page_preload_html(scope: Scope, preview: PreviewData) -> str:
    query_parameters = Request(scope).query_params
    if (
        preview.sitting_date is None
        or _SPEECH_ORDINAL_PARAMETER in query_parameters
        or _SPEECH_ANCHOR_PARAMETER in query_parameters
    ):
        return _NO_PRELOAD
    return get_report_data_preload_html(scope[_PATH_KEY])


def _get_preview_status(preview: PreviewData) -> int:
    if preview.is_found:
        return status.HTTP_200_OK
    return status.HTTP_404_NOT_FOUND


# NOTE: every page's text, and its status while the database fails, depend on whether these two headers say a browser asked, so every page tells caches to keep a separate copy per value
def _get_index_headers() -> dict[str, str]:
    return {
        _CACHE_CONTROL_HEADER: _INDEX_CACHE_CONTROL,
        _VARY_HEADER: _VARY_VALUE,
    }


# NOTE: a few crawlers, such as MistralAI-User, send the header a browser sends on a page load, and they run no JavaScript, so the user agent decides for them
def _is_browser_request(request: Request) -> bool:
    is_document_request = (
        request.headers.get(_FETCH_DESTINATION_HEADER) == _DOCUMENT_DESTINATION
    )
    user_agent = request.headers.get(_USER_AGENT_HEADER, "")
    return is_document_request and not is_crawler_user_agent(user_agent)


class FrontendFiles(StaticFiles):
    def __init__(self, directory: Path, site_url: Optional[str]):
        super().__init__(directory=directory, html=True)
        self.site_url = site_url
        self.index_html = (directory / _INDEX_FILE).read_text()

    def _get_structured_data_html(self, preview: PreviewData) -> str:
        if self.site_url is None:
            return _NO_STRUCTURED_DATA
        return get_structured_data_html(
            self.site_url,
            preview.path,
            preview.report_title,
            preview.sitting_date,
            preview.person_name,
        )

    def _get_feed_link_html(self, preview: PreviewData) -> str:
        if self.site_url is None:
            return _NO_FEED_LINK
        return get_feed_link_html(
            self.site_url,
            preview.path,
            preview.person_name,
            preview.ministry_feed_title,
        )

    def _get_page_response(
        self,
        scope: Scope,
        preview: PreviewData,
        page_text_html: str,
        status_code: int,
    ) -> HTMLResponse:
        return HTMLResponse(
            get_index_html_with_page_text(
                get_index_html_with_preview_tags(
                    self.index_html,
                    get_preview_tags_html(
                        preview.title,
                        preview.description,
                        preview.preview_type,
                        _get_preview_url(self.site_url, preview.path),
                        self._get_structured_data_html(preview),
                        _get_page_preload_html(scope, preview),
                        self._get_feed_link_html(preview),
                    ),
                ),
                page_text_html,
            ),
            status_code=status_code,
            headers=_get_index_headers(),
        )

    # NOTE: React draws the page and replaces the text, so a browser gets an empty root and skips the database reads behind the text
    def _get_browser_response(self, scope: Scope, preview: PreviewData) -> HTMLResponse:
        return self._get_page_response(
            scope, preview, _NO_PAGE_TEXT, _get_preview_status(preview)
        )

    def _get_crawler_failure_response(
        self, scope: Scope, error: SQLAlchemyError
    ) -> HTMLResponse:
        logger.warning(
            "crawler 503 path=%s error=%s message=%s",
            scope[_PATH_KEY],
            type(error).__name__,
            error.orig if isinstance(error, DBAPIError) else _NO_DRIVER_MESSAGE,
        )
        return self._get_page_response(
            scope,
            preview_service.get_default_preview(),
            _NO_PAGE_TEXT,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    # NOTE: a browser keeps the app page, because DigitalOcean's edge swaps a 503 for its own bare page and the reader would lose the app, which can still draw what the API's response cache holds; any other request gets the 503 that tells a crawler to come back later
    def _get_database_failure_response(
        self, scope: Scope, error: SQLAlchemyError
    ) -> HTMLResponse:
        if _is_browser_request(Request(scope)):
            return self._get_browser_response(
                scope, preview_service.get_default_preview()
            )
        return self._get_crawler_failure_response(scope, error)

    async def _get_index_response_from_database(self, scope: Scope) -> Response:
        request = Request(scope)
        is_browser_request = _is_browser_request(request)
        bot_name = get_preview_bot_name(request.headers.get(_USER_AGENT_HEADER, ""))
        if bot_name is not None:
            preview_fetch_service.count_preview_fetch(bot_name, scope[_PATH_KEY])
        query_parameters = request.query_params
        try:
            preview = await run_in_threadpool(
                _get_page_preview,
                scope[_PATH_KEY],
                query_parameters.get(_SPEECH_ORDINAL_PARAMETER),
                query_parameters.get(_SPEECH_ANCHOR_PARAMETER),
            )
        except SQLAlchemyError as error:
            return self._get_database_failure_response(scope, error)
        if not preview.is_found:
            old_report_address_url = await run_in_threadpool(
                get_old_report_address_url, scope[_PATH_KEY], request.url.query
            )
            if old_report_address_url is not None:
                return RedirectResponse(
                    old_report_address_url,
                    status_code=status.HTTP_301_MOVED_PERMANENTLY,
                )
            old_person_address_url = await run_in_threadpool(
                get_old_person_address_url, scope[_PATH_KEY], request.url.query
            )
            if old_person_address_url is not None:
                return RedirectResponse(
                    old_person_address_url,
                    status_code=status.HTTP_301_MOVED_PERMANENTLY,
                )
        if is_browser_request:
            return self._get_browser_response(scope, preview)
        try:
            page_text_html = await run_in_threadpool(
                get_page_text_html,
                scope[_PATH_KEY],
                query_parameters,
                preview,
            )
        except SQLAlchemyError as error:
            return self._get_crawler_failure_response(scope, error)
        return self._get_page_response(
            scope, preview, page_text_html, _get_preview_status(preview)
        )

    async def _get_index_response(self, scope: Scope) -> Response:
        try:
            async with hold_connection_slot():
                return await self._get_index_response_from_database(scope)
        except ConnectionTimeoutError as error:
            return self._get_database_failure_response(scope, error)

    async def get_response(self, path: str, scope: Scope) -> Response:
        try:
            response = await super().get_response(path, scope)
        except HTTPException as error:
            if error.status_code != status.HTTP_404_NOT_FOUND:
                raise
            return await self._get_index_response(scope)
        if path == _DIRECTORY_INDEX_PATH:
            return await self._get_index_response(scope)
        if path.startswith(_ASSETS_PATH_PREFIX):
            response.headers[_CACHE_CONTROL_HEADER] = _ASSET_CACHE_CONTROL
        if path == _FAVICON_PATH:
            response.headers[_CACHE_CONTROL_HEADER] = _FAVICON_CACHE_CONTROL
        return response
