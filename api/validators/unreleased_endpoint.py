from exceptions.endpoint import EndpointNotFoundException
from settings import settings


# NOTE: these take no parameters, because FastAPI would read one as a query parameter and let a visitor turn the endpoint on
def validate_can_read_unreleased_endpoint() -> None:
    if not settings.is_unreleased_endpoints_enabled:
        raise EndpointNotFoundException


def validate_can_read_leave_endpoint() -> None:
    if not settings.is_leave_endpoints_enabled:
        raise EndpointNotFoundException


def validate_can_read_report_link_endpoint() -> None:
    if not settings.is_report_link_endpoints_enabled:
        raise EndpointNotFoundException


def validate_can_read_attached_file_endpoint() -> None:
    if not settings.is_attached_file_endpoints_enabled:
        raise EndpointNotFoundException


def validate_can_read_division_endpoint() -> None:
    if not settings.is_division_endpoint_enabled:
        raise EndpointNotFoundException


def validate_can_read_minutes_endpoint() -> None:
    if not settings.is_minutes_endpoint_enabled:
        raise EndpointNotFoundException
