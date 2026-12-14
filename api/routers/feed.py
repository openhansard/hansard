from hashlib import sha256

from fastapi import APIRouter, Depends, Path, Request, Response, status
from fastapi.responses import RedirectResponse
from sqlmodel import Session
from starlette.concurrency import run_in_threadpool

from database.engine import get_session
from services import feed_count as feed_count_service
from services import ministry_feed as ministry_feed_service
from services import person_feed as person_feed_service
from services import sitting as sitting_service
from utils.atom_feed import ATOM_MEDIA_TYPE
from utils.page_address import (
    get_ministry_feed_path,
    get_person_feed_path,
    get_sittings_feed_path,
)
from validators.request_limits import (
    MAX_INTEGER_COLUMN_VALUE,
    MAX_MINISTRY_SLUG_LENGTH,
    NO_NUL_BYTE_PATTERN,
)

_FEED_CONTENT_TYPE = f"{ATOM_MEDIA_TYPE}; charset=utf-8"
_WEAK_ENTITY_TAG_PREFIX = "W/"
_ENTITY_TAG_SEPARATOR = ","
_ANY_ENTITY_TAG = "*"
_IF_NONE_MATCH_HEADER = "If-None-Match"
_USER_AGENT_HEADER = "User-Agent"

router = APIRouter(tags=["feed"])


def _get_entity_tag(feed_xml: str) -> str:
    return f'"{sha256(feed_xml.encode()).hexdigest()}"'


# NOTE: the edge rewrites a tag between weak and strong depending on whether the reader accepts gzip, so both sides are compared without W/
def _is_entity_tag_matched(if_none_match: str, entity_tag: str) -> bool:
    if if_none_match.strip() == _ANY_ENTITY_TAG:
        return True
    return any(
        sent_entity_tag.strip().removeprefix(_WEAK_ENTITY_TAG_PREFIX) == entity_tag
        for sent_entity_tag in if_none_match.split(_ENTITY_TAG_SEPARATOR)
    )


# NOTE: no-cache, so the edge passes every poll to the server, where it can be counted; the API app's response cache would mark it public for an hour
def _get_feed_response(feed_xml: str, if_none_match: str) -> Response:
    entity_tag = _get_entity_tag(feed_xml)
    headers = {
        "Cache-Control": "no-cache",
        "ETag": f"{_WEAK_ENTITY_TAG_PREFIX}{entity_tag}",
        "X-Robots-Tag": "noindex",
    }
    if _is_entity_tag_matched(if_none_match, entity_tag):
        return Response(status_code=status.HTTP_304_NOT_MODIFIED, headers=headers)
    return Response(feed_xml, media_type=_FEED_CONTENT_TYPE, headers=headers)


# NOTE: async so the count can be sent on the event loop after the answer, with the database read in the thread pool
@router.api_route(
    "/people/{person_id}/feed.xml", methods=["GET", "HEAD"], status_code=200
)
async def get_person_feed(
    request: Request,
    person_id: int = Path(ge=1, le=MAX_INTEGER_COLUMN_VALUE),
    session: Session = Depends(get_session),
) -> Response:
    feed_xml = await run_in_threadpool(
        person_feed_service.get_person_feed, person_id, session
    )
    if feed_xml is None:
        feed_path = await run_in_threadpool(
            person_feed_service.get_person_feed_path_of_old_id, person_id, session
        )
        return RedirectResponse(
            feed_path, status_code=status.HTTP_301_MOVED_PERMANENTLY
        )
    feed_count_service.count_feed_fetch(
        get_person_feed_path(person_id), request.headers.get(_USER_AGENT_HEADER, "")
    )
    return _get_feed_response(feed_xml, request.headers.get(_IF_NONE_MATCH_HEADER, ""))


@router.api_route(
    "/ministries/{ministry_slug}/feed.xml", methods=["GET", "HEAD"], status_code=200
)
async def get_ministry_feed(
    request: Request,
    ministry_slug: str = Path(
        pattern=NO_NUL_BYTE_PATTERN, max_length=MAX_MINISTRY_SLUG_LENGTH
    ),
    session: Session = Depends(get_session),
) -> Response:
    page_slug = await run_in_threadpool(
        ministry_feed_service.get_ministry_page_slug, ministry_slug, session
    )
    if page_slug != ministry_slug:
        return RedirectResponse(
            get_ministry_feed_path(page_slug),
            status_code=status.HTTP_301_MOVED_PERMANENTLY,
        )
    feed_xml = await run_in_threadpool(
        ministry_feed_service.get_ministry_feed, page_slug, session
    )
    feed_count_service.count_feed_fetch(
        get_ministry_feed_path(page_slug), request.headers.get(_USER_AGENT_HEADER, "")
    )
    return _get_feed_response(feed_xml, request.headers.get(_IF_NONE_MATCH_HEADER, ""))


@router.api_route("/sittings/feed.xml", methods=["GET", "HEAD"], status_code=200)
async def get_sittings_feed(
    request: Request, session: Session = Depends(get_session)
) -> Response:
    feed_xml = await run_in_threadpool(sitting_service.get_sittings_feed, session)
    feed_count_service.count_feed_fetch(
        get_sittings_feed_path(), request.headers.get(_USER_AGENT_HEADER, "")
    )
    return _get_feed_response(feed_xml, request.headers.get(_IF_NONE_MATCH_HEADER, ""))
