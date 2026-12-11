from contextlib import suppress

import pytest

from exceptions.search import SearchRateLimitedException
from middleware.search_rate_limit import record_client_search

_MAX_SEARCHES_PER_WINDOW = 30
_MAX_SHARED_ADDRESS_SEARCHES_PER_WINDOW = 300
_MAX_TRACKED_CLIENTS = 2_000


def _record_searches(client_addresses: list[str]) -> None:
    for client_address in client_addresses:
        record_client_search(client_address)


def test_ipv6_addresses_in_one_64_share_one_count() -> None:
    _record_searches([f"2001:db8:1:2::{i:x}" for i in range(_MAX_SEARCHES_PER_WINDOW)])

    with pytest.raises(SearchRateLimitedException):
        record_client_search("2001:db8:1:2:ffff:ffff:ffff:ffff")


def test_ipv6_addresses_in_different_64s_are_counted_apart() -> None:
    _record_searches(["2001:db8:1:2::1"] * _MAX_SEARCHES_PER_WINDOW)

    record_client_search("2001:db8:1:3::1")


def test_an_ipv4_address_is_counted_on_its_own() -> None:
    _record_searches(["198.51.100.7"] * _MAX_SEARCHES_PER_WINDOW)

    record_client_search("198.51.100.8")
    with pytest.raises(SearchRateLimitedException):
        record_client_search("198.51.100.7")


def test_an_ipv4_mapped_address_counts_as_its_ipv4_address() -> None:
    _record_searches(["198.51.100.7"] * _MAX_SEARCHES_PER_WINDOW)

    with pytest.raises(SearchRateLimitedException):
        record_client_search("::ffff:198.51.100.7")


def test_an_address_in_a_shared_range_keeps_the_larger_allowance() -> None:
    _record_searches(["160.79.104.10"] * _MAX_SHARED_ADDRESS_SEARCHES_PER_WINDOW)

    with pytest.raises(SearchRateLimitedException):
        record_client_search("160.79.104.10")


def test_an_unparseable_address_is_counted_as_written() -> None:
    _record_searches(["not an address"] * _MAX_SEARCHES_PER_WINDOW)

    record_client_search("not an address either")
    with pytest.raises(SearchRateLimitedException):
        record_client_search("not an address")


def test_addresses_in_one_64_cannot_push_other_clients_out_of_the_store() -> None:
    _record_searches(["198.51.100.7"] * _MAX_SEARCHES_PER_WINDOW)

    for i in range(_MAX_TRACKED_CLIENTS):
        with suppress(SearchRateLimitedException):
            record_client_search(f"2001:db8:1:2::{i:x}")

    with pytest.raises(SearchRateLimitedException):
        record_client_search("198.51.100.7")
