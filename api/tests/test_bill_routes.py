import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from schemas.bill import GetPersonBillsResponse
from services import bill as bill_service
from settings import settings

_GATE_SETTING_NAME = "is_unreleased_endpoints_enabled"


def _get_no_person_bills(
    person_id: int, page: int, page_size: int, session: Session
) -> GetPersonBillsResponse:
    return GetPersonBillsResponse(
        bills=[], page=page, page_size=page_size, has_next_page=False, total_count=0
    )


def test_a_persons_bills_answer_while_the_setting_is_off(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, False)
    monkeypatch.setattr(bill_service, "get_person_bills", _get_no_person_bills)

    response = api_client.get("/people/1/bills")

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["total_count"] == 0
