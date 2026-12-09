from collections import OrderedDict, deque
from threading import Lock
from time import monotonic

from exceptions.search import SearchRateLimitedException

_MAX_SEARCHES_PER_WINDOW = 30
_WINDOW_SECONDS = 60
_MAX_TRACKED_CLIENTS = 2_000

_search_times_lock = Lock()
_client_address_to_search_times: OrderedDict[str, deque[float]] = OrderedDict()


def _drop_search_times_before(search_times: deque[float], window_start: float) -> None:
    while len(search_times) > 0 and search_times[0] <= window_start:
        search_times.popleft()


def record_client_search(client_address: str) -> None:
    searched_at = monotonic()
    with _search_times_lock:
        search_times = _client_address_to_search_times.setdefault(
            client_address, deque()
        )
        _client_address_to_search_times.move_to_end(client_address)
        _drop_search_times_before(search_times, searched_at - _WINDOW_SECONDS)
        if len(search_times) >= _MAX_SEARCHES_PER_WINDOW:
            raise SearchRateLimitedException
        search_times.append(searched_at)
        if len(_client_address_to_search_times) > _MAX_TRACKED_CLIENTS:
            _client_address_to_search_times.popitem(last=False)
