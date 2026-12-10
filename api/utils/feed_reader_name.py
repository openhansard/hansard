import re
from typing import Optional

_SUBSCRIBER_COUNT = re.compile(r"\b(\d{1,9}) subscribers?\b")
# NOTE: only these services fetch once for many readers and say how many; an app on a reader's own device reports no number
_SUBSCRIBER_COUNTING_READER_NAMES = ("Feedly", "Inoreader", "NewsBlur", "Feedbin")


def get_feed_reader_name(user_agent: str) -> Optional[str]:
    lowered_user_agent = user_agent.lower()
    if "feedly" in lowered_user_agent:
        return "Feedly"
    if "inoreader" in lowered_user_agent:
        return "Inoreader"
    if "newsblur" in lowered_user_agent:
        return "NewsBlur"
    if "feedbin" in lowered_user_agent:
        return "Feedbin"
    if "netnewswire" in lowered_user_agent:
        return "NetNewsWire"
    if "reeder/" in lowered_user_agent:
        return "Reeder"
    if "thunderbird/" in lowered_user_agent:
        return "Thunderbird"
    if "miniflux/" in lowered_user_agent:
        return "Miniflux"
    if "freshrss/" in lowered_user_agent:
        return "FreshRSS"
    return None


def get_feed_subscriber_count(reader_name: str, user_agent: str) -> Optional[int]:
    if reader_name not in _SUBSCRIBER_COUNTING_READER_NAMES:
        return None
    subscriber_count_match = _SUBSCRIBER_COUNT.search(user_agent)
    if subscriber_count_match is None:
        return None
    return int(subscriber_count_match.group(1))
