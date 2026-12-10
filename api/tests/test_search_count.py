from collections import Counter

import pytest

from enums import SearchEndpoint
from exceptions.search import SearchRateLimitedException
from middleware import search_slot
from services import search_count


@pytest.fixture(autouse=True)
def reset_search_counts(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(search_count, "_count_key_to_search_count", Counter())
    monkeypatch.setattr(search_count, "_count_key_to_refusal_count", Counter())
    monkeypatch.setattr(search_count, "_count_key_to_rate_limited_count", Counter())


def test_a_rate_limited_search_is_counted_as_a_search_and_as_rate_limited(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def refuse(_: str) -> None:
        raise SearchRateLimitedException

    monkeypatch.setattr(search_slot, "record_client_search", refuse)

    with pytest.raises(SearchRateLimitedException):
        with search_slot.hold_search_slot(SearchEndpoint.SPEECHES):
            pass

    [count] = search_count.get_search_counts().counts
    assert count.endpoint == SearchEndpoint.SPEECHES
    assert count.search_count == 1
    assert count.rate_limited_count == 1
    assert count.refusal_count == 0


def test_a_search_that_gets_a_slot_is_not_counted_as_rate_limited() -> None:
    with search_slot.hold_search_slot(SearchEndpoint.REPORTS):
        pass

    [count] = search_count.get_search_counts().counts
    assert count.search_count == 1
    assert count.rate_limited_count == 0
