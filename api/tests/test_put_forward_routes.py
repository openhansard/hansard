import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from exceptions.person import PersonNotFoundException
from schemas.put_forward import GetPersonPutForwardResponse
from services import put_forward as put_forward_service


def _get_no_put_forward(
    person_id: int, session: Session
) -> GetPersonPutForwardResponse:
    return GetPersonPutForwardResponse(put_forward=[])


def _raise_person_not_found(
    person_id: int, session: Session
) -> GetPersonPutForwardResponse:
    raise PersonNotFoundException


def test_a_persons_put_forward_answers_with_the_whole_list(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        put_forward_service, "get_person_put_forward", _get_no_put_forward
    )

    response = api_client.get("/people/1/put-forward")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"put_forward": []}


def test_an_unknown_person_answers_not_found(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        put_forward_service, "get_person_put_forward", _raise_person_not_found
    )

    response = api_client.get("/people/1/put-forward")

    assert response.status_code == status.HTTP_404_NOT_FOUND
