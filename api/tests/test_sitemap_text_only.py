from datetime import date, datetime
from typing import Optional

import pytest
from sqlmodel import Session

from database.act import Act
from database.budget_report import BudgetReport
from database.legislative_assembly import LegislativeAssembly
from enums import BudgetReportKind
from middleware.ministry_page import (
    MinistryPage,
    MinistryPageKind,
    MinistryPageReading,
)
from middleware.repealed_act import RepealedAct
from services import sitemap as sitemap_service

_SITE_URL = "https://hansard.example.sg"


class _StubCRUDReport:
    def __init__(self, session: Session):
        pass

    def get_all_sitting_dates(self) -> list:
        return []

    def get_report_id_to_sitting_date_with_text_not_in_report_ids(
        self, excluded_report_ids: list[str]
    ) -> dict[str, datetime]:
        return {"with-text-report": datetime(2024, 1, 9)}

    def get_person_id_to_last_sitting_date_not_in_report_ids(
        self, excluded_report_ids: list[str]
    ) -> dict[Optional[int], datetime]:
        return {}

    def get_parliament_number_to_first_sitting_date(self) -> dict[int, datetime]:
        return {
            15: datetime(2025, 9, 5),
            0: datetime(1955, 4, 22),
            1: datetime(1965, 12, 8),
        }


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


class _StubCRUDBudgetReport:
    def __init__(self, session: Session):
        pass

    def get_all_financial_years_excluding_report_ids(
        self, excluded_report_ids: list[int]
    ) -> list[int]:
        return [1956, 2026]

    def get_all_by_kind_and_is_on_account_distinct_on_financial_year_and_head_code_excluding_report_ids(
        self,
        kind: BudgetReportKind,
        is_on_account: bool,
        excluded_report_ids: list[int],
    ) -> list[BudgetReport]:
        assert (kind, is_on_account) == (BudgetReportKind.HEAD_DEBATE, False)
        return [
            BudgetReport(
                id=row_id,
                financial_year=2026,
                kind=kind,
                head_code=head_code,
                is_on_account=is_on_account,
                sprs_report_id=f"budget-{row_id}#",
            )
            for row_id, head_code in ((1, "V"), (2, "S"))
            if row_id not in excluded_report_ids
        ]


def _get_stub_sso_code_to_repealed_act(session: Session) -> dict[str, RepealedAct]:
    return {
        "CPCR1955": RepealedAct(
            sso_code="CPCR1955",
            title="Criminal Procedure Code",
            repeal_status="Repealed",
            repeal_date=date(2011, 1, 2),
            sso_url="https://sso.agc.gov.sg/Act/CPCR1955/Repealed/20110102",
            commencement_date=None,
            commencement_law_number=None,
            bill_ids=[1],
        )
    }


class _StubCRUDLegislativeAssembly:
    def __init__(self, session: Session):
        pass

    def get_all(self) -> list[LegislativeAssembly]:
        return [
            LegislativeAssembly(
                election_year=election_year,
                polling_day=date(election_year, 4, 2),
                first_sitting_date=date(election_year, 4, 22),
                last_sitting_date=date(election_year + 4, 3, 30),
            )
            for election_year in (1959, 1955)
        ]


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
    monkeypatch.setattr(sitemap_service, "CRUDBudgetReport", _StubCRUDBudgetReport)
    monkeypatch.setattr(
        sitemap_service,
        "get_sso_code_to_repealed_act",
        _get_stub_sso_code_to_repealed_act,
    )
    monkeypatch.setattr(
        sitemap_service, "CRUDLegislativeAssembly", _StubCRUDLegislativeAssembly
    )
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
    monkeypatch.setattr(sitemap_service, "CRUDBudgetReport", _StubCRUDBudgetReport)
    monkeypatch.setattr(
        sitemap_service,
        "get_sso_code_to_repealed_act",
        _get_stub_sso_code_to_repealed_act,
    )
    monkeypatch.setattr(
        sitemap_service, "CRUDLegislativeAssembly", _StubCRUDLegislativeAssembly
    )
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
    assert (
        f"<url><loc>{_SITE_URL}/acts/CPCR1955</loc></url>"
        in file_name_to_xml["sitemap-acts-1.xml"]
    )


def test_the_ministries_file_lists_each_page_by_its_slug_with_no_last_modified_date(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sitemap_service, "CRUDReport", _StubCRUDReport)
    monkeypatch.setattr(sitemap_service, "CRUDPerson", _StubCRUDPerson)
    monkeypatch.setattr(sitemap_service, "CRUDAct", _StubCRUDAct)
    monkeypatch.setattr(sitemap_service, "CRUDBudgetReport", _StubCRUDBudgetReport)
    monkeypatch.setattr(
        sitemap_service,
        "get_sso_code_to_repealed_act",
        _get_stub_sso_code_to_repealed_act,
    )
    monkeypatch.setattr(
        sitemap_service, "CRUDLegislativeAssembly", _StubCRUDLegislativeAssembly
    )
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


def test_the_budgets_file_lists_each_year_and_head_with_no_last_modified_date(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sitemap_service, "CRUDReport", _StubCRUDReport)
    monkeypatch.setattr(sitemap_service, "CRUDPerson", _StubCRUDPerson)
    monkeypatch.setattr(sitemap_service, "CRUDAct", _StubCRUDAct)
    monkeypatch.setattr(sitemap_service, "CRUDBudgetReport", _StubCRUDBudgetReport)
    monkeypatch.setattr(
        sitemap_service,
        "get_sso_code_to_repealed_act",
        _get_stub_sso_code_to_repealed_act,
    )
    monkeypatch.setattr(
        sitemap_service, "CRUDLegislativeAssembly", _StubCRUDLegislativeAssembly
    )
    monkeypatch.setattr(
        sitemap_service, "get_ministry_page_reading", _get_stub_ministry_page_reading
    )
    monkeypatch.setattr(sitemap_service, "get_taken_down_report_ids", lambda _: [2])

    file_name_to_xml = sitemap_service._get_uncached_file_name_to_xml(
        _SITE_URL,
        None,  # type: ignore[arg-type]
    )

    assert "/budgets/2026/head-s" not in file_name_to_xml["sitemap-budgets-1.xml"]
    for budget_path in ("/budgets/1956", "/budgets/2026", "/budgets/2026/head-v"):
        assert (
            f"<url><loc>{_SITE_URL}{budget_path}</loc></url>"
            in file_name_to_xml["sitemap-budgets-1.xml"]
        )


def test_the_pages_file_lists_each_seats_page_but_not_the_latest_address(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sitemap_service, "CRUDReport", _StubCRUDReport)
    monkeypatch.setattr(sitemap_service, "CRUDPerson", _StubCRUDPerson)
    monkeypatch.setattr(sitemap_service, "CRUDAct", _StubCRUDAct)
    monkeypatch.setattr(sitemap_service, "CRUDBudgetReport", _StubCRUDBudgetReport)
    monkeypatch.setattr(
        sitemap_service,
        "get_sso_code_to_repealed_act",
        _get_stub_sso_code_to_repealed_act,
    )
    monkeypatch.setattr(
        sitemap_service, "CRUDLegislativeAssembly", _StubCRUDLegislativeAssembly
    )
    monkeypatch.setattr(
        sitemap_service, "get_ministry_page_reading", _get_stub_ministry_page_reading
    )

    pages_xml = sitemap_service._get_uncached_file_name_to_xml(
        _SITE_URL,
        None,  # type: ignore[arg-type]
    )["sitemap-pages-1.xml"]

    seats_locations = [
        f"<loc>{_SITE_URL}/seats/legislative-assembly-1955</loc>",
        f"<loc>{_SITE_URL}/seats/legislative-assembly-1959</loc>",
        f"<loc>{_SITE_URL}/seats/parliament-1</loc>",
        f"<loc>{_SITE_URL}/seats/parliament-15</loc>",
    ]
    assert all(location in pages_xml for location in seats_locations)
    assert sorted(seats_locations, key=pages_xml.index) == seats_locations
    assert f"<loc>{_SITE_URL}/seats/parliament-0</loc>" not in pages_xml
    assert f"<loc>{_SITE_URL}/seats</loc>" not in pages_xml
