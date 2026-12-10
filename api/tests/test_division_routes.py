import pytest
from fastapi.testclient import TestClient

from exceptions.base import ERRORS, ErrorCode
from main import app
from settings import settings

_DIVISION_SETTING_NAME = "is_division_endpoint_enabled"
_MINUTES_SETTING_NAME = "is_minutes_endpoint_enabled"
_HELD_PATHS_AND_SETTING_NAMES = (
    ("/divisions/bill-750/1", _DIVISION_SETTING_NAME),
    ("/minutes", _MINUTES_SETTING_NAME),
    ("/minutes?status=TEXT_STORED", _MINUTES_SETTING_NAME),
)


@pytest.mark.parametrize("path, setting_name", _HELD_PATHS_AND_SETTING_NAMES)
def test_a_division_or_minutes_endpoint_answers_404_while_the_setting_is_off(
    path: str, setting_name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, setting_name, False)

    response = TestClient(app).get(path)

    assert response.status_code == ERRORS[ErrorCode.ENDPOINT_NOT_FOUND].status_code
    assert response.json()["detail"]["error_code"] == ErrorCode.ENDPOINT_NOT_FOUND


@pytest.mark.parametrize("path, setting_name", _HELD_PATHS_AND_SETTING_NAMES)
def test_a_query_parameter_cannot_turn_a_division_or_minutes_endpoint_on(
    path: str, setting_name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, setting_name, False)

    response = TestClient(app).get(path, params={setting_name: "true"})

    assert response.status_code == ERRORS[ErrorCode.ENDPOINT_NOT_FOUND].status_code
