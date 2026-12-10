import pytest
from fastapi import APIRouter, Depends, FastAPI
from fastapi.testclient import TestClient

from exceptions.base import ERRORS, ErrorCode
from main import app
from settings import AppSettings, settings
from validators.unreleased_endpoint import validate_can_read_unreleased_endpoint

_UNRELEASED_PATH = "/unreleased"
_OK_STATUS_CODE = 200
_GATE_SETTING_NAME = "is_unreleased_endpoints_enabled"
_LEAVE_SETTING_NAME = "is_leave_endpoints_enabled"
_RELEASE_SETTING_NAMES = (
    _GATE_SETTING_NAME,
    _LEAVE_SETTING_NAME,
    "is_report_link_endpoints_enabled",
    "is_attached_file_endpoints_enabled",
    "is_division_endpoint_enabled",
    "is_minutes_endpoint_enabled",
)
_HELD_PATHS_AND_SETTING_NAMES = (
    ("/people/1/leave-periods", _LEAVE_SETTING_NAME),
    ("/leave-periods/latest-sitting", _LEAVE_SETTING_NAME),
    ("/seats?constituency=Aljunied", _GATE_SETTING_NAME),
)


def _get_unreleased_answer() -> dict[str, str]:
    return {}


@pytest.fixture
def unreleased_client() -> TestClient:
    router = APIRouter(dependencies=[Depends(validate_can_read_unreleased_endpoint)])
    router.add_api_route(_UNRELEASED_PATH, _get_unreleased_answer, methods=["GET"])
    unreleased_app = FastAPI()
    unreleased_app.include_router(router)
    return TestClient(unreleased_app)


@pytest.mark.parametrize("setting_name", _RELEASE_SETTING_NAMES)
def test_the_setting_is_off_by_default(setting_name: str) -> None:
    assert AppSettings.model_fields[setting_name].default is False


def test_an_unreleased_endpoint_answers_404_while_the_setting_is_off(
    unreleased_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, False)

    response = unreleased_client.get(_UNRELEASED_PATH)

    assert response.status_code == ERRORS[ErrorCode.ENDPOINT_NOT_FOUND].status_code
    assert response.json()["detail"]["error_code"] == ErrorCode.ENDPOINT_NOT_FOUND


def test_a_query_parameter_cannot_turn_the_setting_on(
    unreleased_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, False)

    response = unreleased_client.get(
        _UNRELEASED_PATH, params={_GATE_SETTING_NAME: "true"}
    )

    assert response.status_code == ERRORS[ErrorCode.ENDPOINT_NOT_FOUND].status_code


def test_an_unreleased_endpoint_answers_while_the_setting_is_on(
    unreleased_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, True)

    response = unreleased_client.get(_UNRELEASED_PATH)

    assert response.status_code == _OK_STATUS_CODE


@pytest.mark.parametrize(("path", "setting_name"), _HELD_PATHS_AND_SETTING_NAMES)
def test_a_leave_or_seat_endpoint_answers_404_while_its_setting_is_off(
    path: str, setting_name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, setting_name, False)

    response = TestClient(app).get(path)

    assert response.status_code == ERRORS[ErrorCode.ENDPOINT_NOT_FOUND].status_code
    assert response.json()["detail"]["error_code"] == ErrorCode.ENDPOINT_NOT_FOUND
