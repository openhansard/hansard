import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from main import app
from schemas.office import GetPersonPrintedRangesResponse
from services import office as office_service
from settings import settings

_GATE_SETTING_NAME = "is_unreleased_endpoints_enabled"


def _get_no_person_printed_ranges(
    person_id: int, session: Session
) -> GetPersonPrintedRangesResponse:
    return GetPersonPrintedRangesResponse(person_id=person_id, memberships=[])


def test_a_persons_printed_ranges_answer_while_the_setting_is_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, False)
    monkeypatch.setattr(
        office_service, "get_person_printed_ranges", _get_no_person_printed_ranges
    )

    response = TestClient(app).get("/people/1/printed-ranges")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"person_id": 1, "memberships": []}
