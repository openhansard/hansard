from datetime import date, datetime, time, timedelta, timezone

_SINGAPORE_TIME_ZONE = timezone(timedelta(hours=8))
_NOON = time(12)


def get_singapore_date(moment: datetime) -> date:
    return moment.astimezone(_SINGAPORE_TIME_ZONE).date()


def get_singapore_noon(day: date) -> datetime:
    return datetime.combine(day, _NOON, _SINGAPORE_TIME_ZONE)
