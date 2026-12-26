import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from exceptions.base import ERRORS, ErrorCode
from exceptions.person import PersonNotFoundException
from main import app
from schemas.division import GetPersonDivisionsResponse
from services import division as division_service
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


def _get_no_person_divisions(
    person_id: int, session: Session
) -> GetPersonDivisionsResponse:
    return GetPersonDivisionsResponse(divisions=[])


def _raise_person_not_found(
    person_id: int, session: Session
) -> GetPersonDivisionsResponse:
    raise PersonNotFoundException


def test_a_persons_recorded_votes_answer_with_the_whole_list(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        division_service, "get_person_divisions", _get_no_person_divisions
    )

    response = api_client.get("/people/1/divisions")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"divisions": []}


def test_the_recorded_votes_of_an_unknown_person_answer_not_found(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        division_service, "get_person_divisions", _raise_person_not_found
    )

    response = api_client.get("/people/1/divisions")

    assert response.status_code == status.HTTP_404_NOT_FOUND
