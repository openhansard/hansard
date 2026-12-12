import asyncio
import logging
from datetime import date, datetime, timezone
from typing import Optional

import httpx

from gateway.analytics import send_analytics_event
from settings import settings
from utils.feed_reader_name import get_feed_reader_name, get_feed_subscriber_count
from utils.singapore_date import get_singapore_date

_EVENT_PATH_PREFIX = "feed-subscribers"
_FEED_FILE_SUFFIX = "/feed.xml"

logger = logging.getLogger(__name__)
_pending_count_tasks: set[asyncio.Task[None]] = set()
# NOTE: only the latest Singapore day is kept, and only the event loop writes it; a deploy forgets it, which repeats a line at most
_date_to_counted_reader_keys: dict[date, set[str]] = {}


# NOTE: the feed's path without its file name, so a person feed keeps the feed-subscribers/people/{id} paths the weekly use check reads
def _get_event_path(
    feed_path: str, reader_name: str, subscriber_count: Optional[int]
) -> str:
    event_path = f"{_EVENT_PATH_PREFIX}{feed_path.removesuffix(_FEED_FILE_SUFFIX)}/{reader_name.lower()}"
    if subscriber_count is None:
        return event_path
    return f"{event_path}/{subscriber_count}"


async def _send_count(
    site_url: str, api_token: str, event_path: str, reader_name: str
) -> None:
    try:
        await send_analytics_event(site_url, api_token, event_path, reader_name)
    except httpx.HTTPError as error:
        logger.warning("goatcounter count failed error=%s", type(error).__name__)


# NOTE: a reader service polls a feed as often as every few minutes, so each service and feed is sent once a day, with that fetch's number; keying on the number too would let a client that invents numbers send an event per request
def count_feed_fetch(feed_path: str, user_agent: str) -> None:
    global _date_to_counted_reader_keys
    site_url = settings.goatcounter_site_url
    api_token = settings.goatcounter_api_token
    if site_url is None or api_token is None:
        return
    reader_name = get_feed_reader_name(user_agent)
    if reader_name is None:
        return
    today = get_singapore_date(datetime.now(timezone.utc))
    if today not in _date_to_counted_reader_keys:
        _date_to_counted_reader_keys = {today: set()}
    counted_reader_keys = _date_to_counted_reader_keys[today]
    reader_key = f"{feed_path}/{reader_name}"
    if reader_key in counted_reader_keys:
        return
    counted_reader_keys.add(reader_key)
    event_path = _get_event_path(
        feed_path, reader_name, get_feed_subscriber_count(reader_name, user_agent)
    )
    count_task = asyncio.get_running_loop().create_task(
        _send_count(site_url, api_token, event_path, reader_name)
    )
    _pending_count_tasks.add(count_task)
    count_task.add_done_callback(_pending_count_tasks.discard)
