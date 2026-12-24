from unittest.mock import MagicMock

import pytest
from sqlmodel import Session

from schemas.preview import PreviewData
from services import preview as preview_service

_REPORT_ID = 7


def _get_preview_of_the_year(
    taken_down_report_ids: list[int], monkeypatch: pytest.MonkeyPatch
) -> PreviewData:
    class _FakeBudgetReport:
        def __init__(self, session: Session):
            pass

        def get_all_financial_years_by_financial_years_excluding_report_ids(
            self, financial_years: list[int], excluded_report_ids: list[int]
        ) -> list[int]:
            return [] if _REPORT_ID in excluded_report_ids else financial_years

    monkeypatch.setattr(preview_service, "CRUDBudgetReport", _FakeBudgetReport)
    monkeypatch.setattr(
        preview_service,
        "get_taken_down_report_ids",
        lambda session: taken_down_report_ids,
    )
    monkeypatch.setattr(preview_service, "_cache_key_to_cached_preview", {})
    return preview_service.get_preview("/budgets/2000", None, None, MagicMock())


def test_a_year_whose_only_report_is_taken_down_has_no_preview(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert not _get_preview_of_the_year([_REPORT_ID], monkeypatch).is_found


def test_a_year_with_a_report_left_has_a_preview(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    preview = _get_preview_of_the_year([], monkeypatch)

    assert preview.is_found
    assert preview.title == "Budget 2000"
