import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from database.engine import engine
from database.report import Report
from exceptions.base import ERRORS, ErrorCode
from schemas.parliament import GetAllParliamentsResponse
from schemas.sitting import GetAllSittingsResponse, GetSittingResponse

pytestmark = pytest.mark.database

_LEGISLATIVE_ASSEMBLY_ELECTION_YEARS = (1955, 1959, 1963)
_UNKNOWN_ASSEMBLY_ELECTION_YEAR = 1800


def test_all_parliaments_answer_200_with_their_shape(api_client: TestClient) -> None:
    response = api_client.get("/parliaments")

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["cache-control"] == "public, max-age=3600"
    body = response.json()
    assert (
        GetAllParliamentsResponse.model_validate(body).model_dump(mode="json") == body
    )
    assert body["parliaments"]


def test_all_parliaments_list_the_legislative_assemblies(
    api_client: TestClient,
) -> None:
    legislative_assemblies = api_client.get("/parliaments").json()[
        "legislative_assemblies"
    ]

    assert (
        tuple(
            legislative_assembly["election_year"]
            for legislative_assembly in legislative_assemblies
        )
        == _LEGISLATIVE_ASSEMBLY_ELECTION_YEARS
    )


def test_all_sittings_of_a_parliament_answer_200_with_their_shape(
    api_client: TestClient,
) -> None:
    parliaments = api_client.get("/parliaments").json()["parliaments"]
    parliament_number = max(
        parliament["parliament_number"] for parliament in parliaments
    )

    response = api_client.get(
        "/sittings", params={"parliament_number": parliament_number}
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["cache-control"] == "public, max-age=3600"
    body = response.json()
    assert GetAllSittingsResponse.model_validate(body).model_dump(mode="json") == body
    assert body["sittings"]


def test_an_unknown_assembly_term_answers_the_assembly_not_found_error(
    api_client: TestClient,
) -> None:
    response = api_client.get(
        "/sittings",
        params={"assembly_election_year": _UNKNOWN_ASSEMBLY_ELECTION_YEAR},
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {
        "detail": {
            "error_code": ErrorCode.LEGISLATIVE_ASSEMBLY_NOT_FOUND.value,
            "message": ERRORS[ErrorCode.LEGISLATIVE_ASSEMBLY_NOT_FOUND].message,
        }
    }


def test_the_sittings_list_with_no_filter_answers_422(api_client: TestClient) -> None:
    response = api_client.get("/sittings")

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_a_sitting_answers_200_with_its_shape(api_client: TestClient) -> None:
    with Session(engine) as session:
        sitting_date = session.exec(
            select(Report.sitting_date).order_by(Report.sitting_date.desc()).limit(1)
        ).one()

    response = api_client.get(f"/sittings/{sitting_date.date().isoformat()}")

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["cache-control"] == "public, max-age=3600"
    body = response.json()
    assert GetSittingResponse.model_validate(body).model_dump(mode="json") == body
    assert body["reports"]
