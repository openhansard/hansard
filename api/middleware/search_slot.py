from collections.abc import Generator
from contextlib import contextmanager
from threading import BoundedSemaphore

from psycopg.errors import QueryCanceled
from sqlalchemy.exc import OperationalError

from enums import SearchEndpoint
from exceptions.search import (
    SearchBusyException,
    SearchRateLimitedException,
    SearchTimedOutException,
)
from middleware.client_address import get_client_address
from middleware.search_rate_limit import record_client_search
from services.search_count import (
    count_search,
    count_search_rate_limited,
    count_search_refusal,
    count_search_timed_out,
)

_MAX_RUNNING_SEARCHES = 3

_search_slots = BoundedSemaphore(_MAX_RUNNING_SEARCHES)


@contextmanager
def hold_search_slot(search_endpoint: SearchEndpoint) -> Generator[None, None, None]:
    count_search(search_endpoint)
    try:
        record_client_search(get_client_address())
    except SearchRateLimitedException:
        count_search_rate_limited(search_endpoint)
        raise
    if not _search_slots.acquire(blocking=False):
        count_search_refusal(search_endpoint)
        raise SearchBusyException
    try:
        yield
    except OperationalError as error:
        if isinstance(error.orig, QueryCanceled):
            count_search_timed_out(search_endpoint)
            raise SearchTimedOutException
        raise
    finally:
        _search_slots.release()
