from datetime import date, datetime
from typing import Optional
from unittest.mock import MagicMock

import pytest
from sqlmodel import Session

from database.legislative_assembly import LegislativeAssembly
from services import preview as preview_service


class _StubCRUDReport:
    def __init__(self, session: Session):
        pass

    def get_parliament_number_to_first_sitting_date(self) -> dict[int, datetime]:
        return {
            0: datetime(1955, 4, 22),
            4: datetime(1977, 2, 7),
            15: datetime(2025, 9, 5),
        }


class _StubCRUDLegislativeAssembly:
    def __init__(self, session: Session):
        pass

    def get(self, election_year: int) -> Optional[LegislativeAssembly]:
        if election_year != 1955:
            return None
        return LegislativeAssembly(
            election_year=1955,
            polling_day=date(1955, 4, 2),
            first_sitting_date=date(1955, 4, 22),
            last_sitting_date=date(1959, 3, 30),
        )


@pytest.fixture(autouse=True)
def stub_legislatures(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(preview_service, "CRUDReport", _StubCRUDReport)
    monkeypatch.setattr(
        preview_service, "CRUDLegislativeAssembly", _StubCRUDLegislativeAssembly
    )
    monkeypatch.setattr(preview_service, "_cache_key_to_cached_preview", {})


def test_a_parliament_seats_page_is_titled_by_its_parliament() -> None:
    preview = preview_service.get_preview(
        "/seats/parliament-4", None, None, MagicMock()
    )

    assert preview.is_found
    assert preview.title == "Parliament 4 · Seats"
    assert preview.path == "/seats/parliament-4"
    assert preview.description == "Opened: 7 February 1977"


def test_an_assembly_seats_page_is_titled_by_its_term_years() -> None:
    preview = preview_service.get_preview(
        "/seats/legislative-assembly-1955", None, None, MagicMock()
    )

    assert preview.is_found
    assert preview.title == "Legislative Assembly (1955 to 1959) · Seats"
    assert preview.path == "/seats/legislative-assembly-1955"
    assert preview.description == "Opened: 22 April 1955"


def test_the_seats_address_takes_the_latest_parliament_as_its_canonical_page() -> None:
    preview = preview_service.get_preview("/seats", None, None, MagicMock())

    assert preview.is_found
    assert preview.title == "Parliament 15 · Seats"
    assert preview.path == "/seats/parliament-15"
    assert preview.description == "Opened: 5 September 2025"


@pytest.mark.parametrize(
    "path",
    [
        "/seats/parliament-0",
        "/seats/parliament-04",
        "/seats/parliament-16",
        "/seats/legislative-assembly-1957",
        "/seats/legislative-assembly-55",
        "/seats/assembly-1955",
    ],
)
def test_a_seats_address_with_no_legislature_is_not_found(path: str) -> None:
    assert not preview_service.get_preview(path, None, None, MagicMock()).is_found
