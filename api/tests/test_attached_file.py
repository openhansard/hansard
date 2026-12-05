from datetime import date, datetime, timedelta, timezone
from typing import Optional

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from database.attached_file import AttachedFile
from database.attached_file_address_check import AttachedFileAddressCheck
from database.attached_file_pointer import AttachedFilePointer
from database.report import Report
from database.sitting import Sitting
from enums import AttachedFileAddressFinding, AttachedFileKind, ReportType
from exceptions.base import ERRORS, ErrorCode
from middleware import takedown
from services import attached_file as attached_file_service
from settings import settings
from utils.attached_file_url import get_attached_file_url

_GATE_SETTING_NAME = "is_attached_file_endpoints_enabled"
_ATTACHED_FILE_PATHS = (
    "/reports/a/attached-files",
    "/sittings/2020-01-01/attached-files",
)
_DOWNLOAD_URL_PREFIX = "https://sprs.parl.gov.sg/search/search/download?value="


@pytest.mark.parametrize("path", _ATTACHED_FILE_PATHS)
def test_an_attached_file_endpoint_answers_404_while_the_setting_is_off(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch, path: str
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, False)

    response = api_client.get(path)

    assert response.status_code == ERRORS[ErrorCode.ENDPOINT_NOT_FOUND].status_code
    assert response.json()["detail"]["error_code"] == ErrorCode.ENDPOINT_NOT_FOUND


@pytest.mark.parametrize(
    ("download_value", "expected_url"),
    [
        (None, None),
        (
            "20210301/annex-1.pdf",
            f"{_DOWNLOAD_URL_PREFIX}20210301/annex-1.pdf",
        ),
        (
            "PDFs/trailing space.pdf ",
            f"{_DOWNLOAD_URL_PREFIX}PDFs/trailing%20space.pdf%20",
        ),
        ("PDFs/café.pdf", f"{_DOWNLOAD_URL_PREFIX}PDFs/caf%C3%A9.pdf"),
        ("a&b=c#d?e", f"{_DOWNLOAD_URL_PREFIX}a%26b%3Dc%23d%3Fe"),
    ],
)
def test_the_download_address_is_built_from_the_stored_value(
    download_value: Optional[str], expected_url: Optional[str]
) -> None:
    assert get_attached_file_url(download_value) == expected_url


_SINGAPORE_TIME_ZONE = timezone(timedelta(hours=8))
_SITTING_DATE = date(2025, 3, 3)
_REPORT_SLUG = "attached-1"
_ANSWERED_VALUE = "2025/answered.pdf"
_FAILED_VALUE = "2025/failed.pdf"
_RECOVERED_VALUE = "2025/recovered.pdf"
_UNCHECKED_VALUE = "2025/unchecked.pdf"


def _get_check(
    download_value: str, checked_at: datetime, finding: AttachedFileAddressFinding
) -> AttachedFileAddressCheck:
    return AttachedFileAddressCheck(
        id=1,
        download_value=download_value,
        checked_at=checked_at,
        status_code=403,
        content_type=None,
        content_disposition=None,
        is_body_empty=False,
        finding=finding,
    )


def _get_pointer(
    ordinal: int, download_value: Optional[str], attached_file_id: Optional[int]
) -> AttachedFilePointer:
    return AttachedFilePointer(
        id=ordinal,
        ordinal=ordinal,
        printed_text=f"pointer {ordinal}",
        download_value=download_value,
        speech_ordinal=ordinal,
        sprs_report_id=_REPORT_SLUG + "#",
        attached_file_id=attached_file_id,
    )


def _get_attached_file(
    attached_file_id: int, download_value: Optional[str]
) -> AttachedFile:
    return AttachedFile(
        id=attached_file_id,
        kind=AttachedFileKind.ANNEX,
        sprs_file_id=attached_file_id,
        printed_title=f"file {attached_file_id}",
        file_name=f"file {attached_file_id}",
        download_value=download_value,
        sitting_id=1,
    )


def _stub_reads(
    monkeypatch: pytest.MonkeyPatch,
    pointers: list[AttachedFilePointer],
    attached_files: list[AttachedFile],
    checks: list[AttachedFileAddressCheck],
) -> list[list[str]]:
    report = Report(
        id=1,
        volume_number=1,
        parliament_number=1,
        sitting_date=datetime.combine(_SITTING_DATE, datetime.min.time()),
        speech_number=1,
        title="title",
        report_id=_REPORT_SLUG + "#",
        report_type=ReportType.ORAL_ANSWER,
        report_version="1",
    )
    asked_download_values: list[list[str]] = []

    class _FakeReport:
        def __init__(self, session: Session):
            pass

        def get_by_report_id(self, report_id: str) -> Optional[Report]:
            return report if report_id == report.report_id else None

        def get_all_by_sitting_date(self, sitting_date: datetime) -> list[Report]:
            return [report]

    class _FakeSitting:
        def __init__(self, session: Session):
            pass

        def get_by_sitting_date(self, sitting_date: str) -> Sitting:
            return Sitting(id=1, sitting_date=sitting_date)

    class _FakeAttachedFilePointer:
        def __init__(self, session: Session):
            pass

        def get_all_by_sprs_report_ids(
            self, sprs_report_ids: list[str]
        ) -> list[AttachedFilePointer]:
            return pointers

    class _FakeAttachedFile:
        def __init__(self, session: Session):
            pass

        def get_by_ids(self, attached_file_ids: list[int]) -> list[AttachedFile]:
            return [
                attached_file
                for attached_file in attached_files
                if attached_file.id in attached_file_ids
            ]

        def get_all_by_sitting_id(self, sitting_id: int) -> list[AttachedFile]:
            return attached_files

    class _FakeAttachedFileAddressCheck:
        def __init__(self, session: Session):
            pass

        def get_all_latest_by_download_values(
            self, download_values: list[str]
        ) -> list[AttachedFileAddressCheck]:
            asked_download_values.append(download_values)
            latest_checks: dict[str, AttachedFileAddressCheck] = {}
            for check in sorted(checks, key=lambda check: check.checked_at):
                if check.download_value in download_values:
                    latest_checks[check.download_value] = check
            return list(latest_checks.values())

    monkeypatch.setattr(attached_file_service, "CRUDReport", _FakeReport)
    monkeypatch.setattr(attached_file_service, "CRUDSitting", _FakeSitting)
    monkeypatch.setattr(
        attached_file_service, "CRUDAttachedFilePointer", _FakeAttachedFilePointer
    )
    monkeypatch.setattr(attached_file_service, "CRUDAttachedFile", _FakeAttachedFile)
    monkeypatch.setattr(
        attached_file_service,
        "CRUDAttachedFileAddressCheck",
        _FakeAttachedFileAddressCheck,
    )
    monkeypatch.setattr(takedown, "_TAKEN_DOWN_REPORT_SLUGS", [])
    return asked_download_values


def _get_checks() -> list[AttachedFileAddressCheck]:
    return [
        _get_check(
            _FAILED_VALUE,
            datetime(2026, 11, 29, 10, 0, tzinfo=_SINGAPORE_TIME_ZONE),
            AttachedFileAddressFinding.FAILED,
        ),
        _get_check(
            _RECOVERED_VALUE,
            datetime(2026, 11, 29, 10, 0, tzinfo=_SINGAPORE_TIME_ZONE),
            AttachedFileAddressFinding.FAILED,
        ),
        _get_check(
            _RECOVERED_VALUE,
            datetime(2026, 12, 5, 10, 0, tzinfo=_SINGAPORE_TIME_ZONE),
            AttachedFileAddressFinding.ANSWERED,
        ),
        _get_check(
            _ANSWERED_VALUE,
            datetime(2026, 11, 29, 10, 0, tzinfo=_SINGAPORE_TIME_ZONE),
            AttachedFileAddressFinding.ANSWERED,
        ),
    ]


def test_a_report_pointer_carries_the_date_of_a_failed_latest_check(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _stub_reads(
        monkeypatch,
        [
            _get_pointer(1, _FAILED_VALUE, None),
            _get_pointer(2, _RECOVERED_VALUE, None),
            _get_pointer(3, _ANSWERED_VALUE, None),
            _get_pointer(4, _UNCHECKED_VALUE, None),
            _get_pointer(5, None, None),
        ],
        [],
        _get_checks(),
    )

    response = attached_file_service.get_report_attached_files(_REPORT_SLUG, Session())

    assert [pointer.failed_check_date for pointer in response.pointers] == [
        date(2026, 11, 29),
        None,
        None,
        None,
        None,
    ]


def test_a_report_page_asks_for_its_addresses_in_one_query(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked_download_values = _stub_reads(
        monkeypatch,
        [
            _get_pointer(1, _FAILED_VALUE, None),
            _get_pointer(2, _FAILED_VALUE, None),
            _get_pointer(3, None, None),
        ],
        [],
        _get_checks(),
    )

    attached_file_service.get_report_attached_files(_REPORT_SLUG, Session())

    assert asked_download_values == [[_FAILED_VALUE]]


def test_the_check_date_is_the_singapore_date_not_the_utc_date(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _stub_reads(
        monkeypatch,
        [_get_pointer(1, _FAILED_VALUE, None)],
        [],
        [
            _get_check(
                _FAILED_VALUE,
                datetime(2026, 11, 29, 1, 30, tzinfo=_SINGAPORE_TIME_ZONE).astimezone(
                    timezone.utc
                ),
                AttachedFileAddressFinding.FAILED,
            )
        ],
    )

    response = attached_file_service.get_report_attached_files(_REPORT_SLUG, Session())

    assert response.pointers[0].failed_check_date == date(2026, 11, 29)


def test_a_sitting_carries_the_date_on_its_files_and_their_pointers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked_download_values = _stub_reads(
        monkeypatch,
        [
            _get_pointer(1, _FAILED_VALUE, 1),
            _get_pointer(2, _RECOVERED_VALUE, 2),
            _get_pointer(3, _FAILED_VALUE, None),
        ],
        [
            _get_attached_file(1, _FAILED_VALUE),
            _get_attached_file(2, _RECOVERED_VALUE),
            _get_attached_file(3, None),
        ],
        _get_checks(),
    )

    response = attached_file_service.get_sitting_attached_files(
        _SITTING_DATE, Session()
    )

    assert [file.failed_check_date for file in response.files] == [
        date(2026, 11, 29),
        None,
        None,
    ]
    assert [
        pointer.failed_check_date
        for file in response.files
        for pointer in file.pointers
    ] == [date(2026, 11, 29), None]
    assert [pointer.failed_check_date for pointer in response.unlisted_pointers] == [
        date(2026, 11, 29)
    ]
    assert asked_download_values == [[_FAILED_VALUE, _RECOVERED_VALUE]]
