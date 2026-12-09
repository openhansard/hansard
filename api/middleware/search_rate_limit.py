from collections import OrderedDict, deque
from ipaddress import ip_address, ip_network
from threading import Lock
from time import monotonic

from exceptions.search import SearchRateLimitedException

_MAX_SEARCHES_PER_WINDOW = 30
_MAX_SHARED_ADDRESS_SEARCHES_PER_WINDOW = 300
# NOTE: the two outbound ranges Anthropic lists as the addresses it makes MCP tool calls from, https://platform.claude.com/docs/en/api/ip-addresses, checked on 9 Dec 2026; the page lists no outbound IPv6 range. Every claude.ai user's calls share them, so each address gets the larger allowance
_SHARED_ADDRESS_NETWORKS = (
    ip_network("160.79.104.0/21"),
    ip_network("153.61.208.0/20"),
)
_WINDOW_SECONDS = 60
_MAX_TRACKED_CLIENTS = 2_000

_search_times_lock = Lock()
_client_address_to_search_times: OrderedDict[str, deque[float]] = OrderedDict()


def _drop_search_times_before(search_times: deque[float], window_start: float) -> None:
    while len(search_times) > 0 and search_times[0] <= window_start:
        search_times.popleft()


def _drop_clients_last_searched_before(window_start: float) -> None:
    while len(_client_address_to_search_times) > 0:
        least_recent_search_times = next(iter(_client_address_to_search_times.values()))
        if (
            len(least_recent_search_times) > 0
            and least_recent_search_times[-1] > window_start
        ):
            return
        _client_address_to_search_times.popitem(last=False)


def _get_max_searches_per_window(client_address: str) -> int:
    try:
        parsed_address = ip_address(client_address)
    except ValueError:
        return _MAX_SEARCHES_PER_WINDOW
    if any(parsed_address in network for network in _SHARED_ADDRESS_NETWORKS):
        return _MAX_SHARED_ADDRESS_SEARCHES_PER_WINDOW
    return _MAX_SEARCHES_PER_WINDOW


def record_client_search(client_address: str) -> None:
    searched_at = monotonic()
    with _search_times_lock:
        _drop_clients_last_searched_before(searched_at - _WINDOW_SECONDS)
        search_times = _client_address_to_search_times.setdefault(
            client_address, deque()
        )
        _client_address_to_search_times.move_to_end(client_address)
        _drop_search_times_before(search_times, searched_at - _WINDOW_SECONDS)
        if len(search_times) >= _get_max_searches_per_window(client_address):
            raise SearchRateLimitedException
        search_times.append(searched_at)
        if len(_client_address_to_search_times) > _MAX_TRACKED_CLIENTS:
            _client_address_to_search_times.popitem(last=False)
