from pathlib import Path
from typing import Optional

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlalchemy.exc import ProgrammingError, SQLAlchemyError
from sqlmodel import Session
from starlette.applications import Starlette
from starlette.routing import Mount

from database.person import Person
from database.person_redirect import PersonRedirect
from middleware import frontend
from services import person as person_service
from services import preview as preview_service

_KEPT_PERSON_PATH = "/people/8-lee-kuan-yew"
_TOO_LONG_ID_DIGIT_COUNT = 5000


class _FakePersonRedirect:
    person_redirects: list[PersonRedirect] = []
    error_to_raise: Optional[SQLAlchemyError] = None

    def __init__(self, session: Session):
        self.session = session

    def get(self, old_person_id: int) -> Optional[PersonRedirect]:
        if self.error_to_raise is not None:
            raise self.error_to_raise
        return next(
            (
                person_redirect
                for person_redirect in self.person_redirects
                if person_redirect.old_person_id == old_person_id
            ),
            None,
        )


class _FakePerson:
    persons: list[Person] = []

    def __init__(self, session: Session):
        self.session = session

    def get(self, person_id: int) -> Optional[Person]:
        return next((person for person in self.persons if person.id == person_id), None)


@pytest.fixture
def old_id_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    (tmp_path / "index.html").write_text("<html><head></head></html>")
    monkeypatch.setattr(
        frontend,
        "_get_page_preview",
        lambda path, ordinal, anchor: preview_service.get_not_found_preview(),
    )
    monkeypatch.setattr(person_service, "CRUDPersonRedirect", _FakePersonRedirect)
    monkeypatch.setattr(person_service, "CRUDPerson", _FakePerson)
    monkeypatch.setattr(
        _FakePersonRedirect,
        "person_redirects",
        [PersonRedirect(old_person_id=9, person_id=8)],
    )
    monkeypatch.setattr(_FakePersonRedirect, "error_to_raise", None)
    monkeypatch.setattr(
        _FakePerson, "persons", [Person(id=8, canonical_name="Lee Kuan Yew")]
    )
    return TestClient(
        Starlette(
            routes=[Mount("/", frontend.FrontendFiles(tmp_path, None), name="frontend")]
        ),
        follow_redirects=False,
    )


def test_an_old_person_id_redirects_to_the_kept_person(
    old_id_client: TestClient,
) -> None:
    response = old_id_client.get("/people/9")

    assert response.status_code == status.HTTP_301_MOVED_PERMANENTLY
    assert response.headers["location"] == _KEPT_PERSON_PATH


def test_an_old_person_id_with_its_old_slug_redirects_to_the_kept_person(
    old_id_client: TestClient,
) -> None:
    response = old_id_client.get("/people/9-lee-kuan-yew-p2")

    assert response.status_code == status.HTTP_301_MOVED_PERMANENTLY
    assert response.headers["location"] == _KEPT_PERSON_PATH


def test_the_redirect_keeps_the_query_string(old_id_client: TestClient) -> None:
    response = old_id_client.get("/people/9?ref=mail")

    assert response.status_code == status.HTTP_301_MOVED_PERMANENTLY
    assert response.headers["location"] == f"{_KEPT_PERSON_PATH}?ref=mail"


def test_an_id_with_no_redirect_row_stays_not_found(
    old_id_client: TestClient,
) -> None:
    response = old_id_client.get("/people/10")

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_a_redirect_whose_person_is_missing_stays_not_found(
    old_id_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_FakePerson, "persons", [])

    response = old_id_client.get("/people/9")

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_a_missing_table_stays_not_found(
    old_id_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        _FakePersonRedirect,
        "error_to_raise",
        ProgrammingError(
            "SELECT person_redirect",
            {},
            Exception('relation "person_redirect" does not exist'),
        ),
    )

    response = old_id_client.get("/people/9")

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_an_id_too_long_for_an_integer_stays_not_found(
    old_id_client: TestClient,
) -> None:
    response = old_id_client.get("/people/" + "9" * _TOO_LONG_ID_DIGIT_COUNT)

    assert response.status_code == status.HTTP_404_NOT_FOUND
