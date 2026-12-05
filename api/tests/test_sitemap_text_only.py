from datetime import date, datetime
from typing import Optional

import pytest
from sqlmodel import Session

from database.act import Act
from database.report import Report
from middleware.ministry_page import (
    MinistryPage,
    MinistryPageKind,
    MinistryPageReading,
)
from services import sitemap as sitemap_service

_SITE_URL = "https://hansard.example.sg"


class _StubCRUDReport:
    def __init__(self, session: Session):
        pass

    def get_all_sitting_dates(self) -> list:
        return []

    def get_all_with_text_not_in_report_ids(
        self, excluded_report_ids: list[str]
    ) -> list[Report]:
        return [Report(report_id="with-text-report", sitting_date=datetime(2024, 1, 9))]

    def get_person_id_to_last_sitting_date_not_in_report_ids(
        self, excluded_report_ids: list[str]
    ) -> dict[Optional[int], datetime]:
        return {}


class _StubCRUDPerson:
    def __init__(self, session: Session):
        pass

    def get_all(self) -> list:
        return []


class _StubCRUDAct:
    def __init__(self, session: Session):
        pass

    def get_all(self) -> list[Act]:
        return [Act(id=1, sso_code="CAMC1999A2007", title="Carriage by Air Act")]


def _get_stub_ministry_page_reading(session: Session) -> MinistryPageReading:
    return MinistryPageReading(
        ministry_pages=[
            MinistryPage(
                slug="manpower",
                name="Manpower",
                kind=MinistryPageKind.MINISTRY,
                parts=[],
            )
        ],
        latest_sitting_date=date(2026, 11, 4),
        ministry_id_to_ministry={},
        ministry_see_alsos=[],
        printed_range_id_and_lane_name_to_page_slug={},
    )


def test_the_reports_file_lists_only_the_reports_the_crud_returns_as_having_text(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sitemap_service, "CRUDReport", _StubCRUDReport)
    monkeypatch.setattr(sitemap_service, "CRUDPerson", _StubCRUDPerson)
    monkeypatch.setattr(sitemap_service, "CRUDAct", _StubCRUDAct)
    monkeypatch.setattr(
        sitemap_service, "get_ministry_page_reading", _get_stub_ministry_page_reading
    )

    file_name_to_xml = sitemap_service._get_uncached_file_name_to_xml(
        _SITE_URL,
        None,  # type: ignore[arg-type]
    )

    assert "with-text-report" in file_name_to_xml["sitemap-reports-1.xml"]
    assert "no-text-report" not in file_name_to_xml["sitemap-reports-1.xml"]


def test_the_acts_file_lists_each_act_by_its_sso_code_with_no_last_modified_date(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sitemap_service, "CRUDReport", _StubCRUDReport)
    monkeypatch.setattr(sitemap_service, "CRUDPerson", _StubCRUDPerson)
    monkeypatch.setattr(sitemap_service, "CRUDAct", _StubCRUDAct)
    monkeypatch.setattr(
        sitemap_service, "get_ministry_page_reading", _get_stub_ministry_page_reading
    )

    file_name_to_xml = sitemap_service._get_uncached_file_name_to_xml(
        _SITE_URL,
        None,  # type: ignore[arg-type]
    )

    assert (
        f"<url><loc>{_SITE_URL}/acts/CAMC1999A2007</loc></url>"
        in file_name_to_xml["sitemap-acts-1.xml"]
    )


def test_the_ministries_file_lists_each_page_by_its_slug_with_no_last_modified_date(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sitemap_service, "CRUDReport", _StubCRUDReport)
    monkeypatch.setattr(sitemap_service, "CRUDPerson", _StubCRUDPerson)
    monkeypatch.setattr(sitemap_service, "CRUDAct", _StubCRUDAct)
    monkeypatch.setattr(
        sitemap_service, "get_ministry_page_reading", _get_stub_ministry_page_reading
    )

    file_name_to_xml = sitemap_service._get_uncached_file_name_to_xml(
        _SITE_URL,
        None,  # type: ignore[arg-type]
    )

    assert (
        f"<url><loc>{_SITE_URL}/ministries/manpower</loc></url>"
        in file_name_to_xml["sitemap-ministries-1.xml"]
    )
