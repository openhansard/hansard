import hashlib
from collections.abc import Generator
from datetime import datetime
from typing import Optional

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlalchemy import Connection, create_engine
from sqlmodel import text

from settings import settings

pytestmark = pytest.mark.database

_SITTING_DATE = datetime(1900, 1, 5)
_REPORT_SLUG_PATTERN = "TEST-TEXT-CHANGE-%"
_UNCHECKED_REPORT_SLUG = "TEST-TEXT-CHANGE-1"
_REVISED_REPORT_SLUG = "TEST-TEXT-CHANGE-2"
_OTHER_VERSION_REPORT_SLUG = "TEST-TEXT-CHANGE-3"
_TWICE_REVISED_REPORT_SLUG = "TEST-TEXT-CHANGE-4"
_RETURNED_REPORT_SLUG = "TEST-TEXT-CHANGE-5"
_REVISED_TEXT = "<p>Revised text, with ½ and café.</p>"
_FIRST_TEXT = "<p>First text.</p>"
_SECOND_REVISION_TEXT = "<p>Second revision.</p>"


def _get_content_hash(content: str) -> str:
    return hashlib.sha256(content.encode(encoding="utf-8")).hexdigest()


def _insert_report(
    connection: Connection, slug: str, speech_number: int, content: str
) -> None:
    connection.execute(
        text(
            "INSERT INTO report (volume_number, parliament_number, sitting_date, "
            "speech_number, original_title, title, report_id, report_type, "
            "report_version, content) VALUES (1, 0, :sitting_date, :speech_number, "
            ":title, :title, :report_id, 'motion', 'sprs3', :content)"
        ),
        {
            "sitting_date": _SITTING_DATE,
            "speech_number": speech_number,
            "title": slug,
            "report_id": slug + "#",
            "content": content,
        },
    )


def _insert_recheck_run(connection: Connection) -> int:
    return connection.execute(
        text(
            "INSERT INTO recheck_run (reports_rechecked, window_reports_rechecked, "
            "reports_changed, reports_without_text, started_at, status) "
            "VALUES (0, 0, 0, 0, CAST('2100-01-01 00:00:00+00' AS timestamptz), "
            "'SUCCEEDED') RETURNING id"
        )
    ).scalar_one()


def _insert_recheck(
    connection: Connection,
    recheck_run_id: int,
    slug: str,
    checked_at: str,
    outcome: str,
    fetched_content: Optional[str],
) -> None:
    connection.execute(
        text(
            "INSERT INTO report_recheck (report_id, fetched_content_hash, "
            "fetched_content, checked_at, outcome, recheck_run_id) VALUES "
            "(:report_id, :fetched_content_hash, :fetched_content, "
            "CAST(:checked_at AS timestamptz), :outcome, :recheck_run_id)"
        ),
        {
            "report_id": slug + "#",
            "fetched_content_hash": None
            if fetched_content is None
            else _get_content_hash(fetched_content),
            "fetched_content": fetched_content if outcome == "CHANGED" else None,
            "checked_at": checked_at,
            "outcome": outcome,
            "recheck_run_id": recheck_run_id,
        },
    )


def _delete_seeded_rows(connection: Connection) -> None:
    recheck_run_ids = (
        connection.execute(
            text(
                "SELECT DISTINCT recheck_run_id FROM report_recheck "
                "WHERE report_id LIKE :pattern"
            ),
            {"pattern": _REPORT_SLUG_PATTERN},
        )
        .scalars()
        .all()
    )
    connection.execute(
        text("DELETE FROM report_recheck WHERE report_id LIKE :pattern"),
        {"pattern": _REPORT_SLUG_PATTERN},
    )
    connection.execute(
        text("DELETE FROM recheck_run WHERE id = ANY(:ids)"),
        {"ids": list(recheck_run_ids)},
    )
    connection.execute(
        text("DELETE FROM report WHERE report_id LIKE :pattern"),
        {"pattern": _REPORT_SLUG_PATTERN},
    )


@pytest.fixture
def seeded_reports() -> Generator[None, None, None]:
    writable_engine = create_engine(settings.database_url)
    try:
        with writable_engine.begin() as connection:
            if (
                connection.execute(
                    text("SELECT to_regclass('public.report_recheck')")
                ).scalar_one()
                is None
            ):
                pytest.skip("report_recheck is not on the scratch database")
            _delete_seeded_rows(connection)
        try:
            with writable_engine.begin() as connection:
                recheck_run_id = _insert_recheck_run(connection)
                _insert_report(connection, _UNCHECKED_REPORT_SLUG, 1, _FIRST_TEXT)
                _insert_report(connection, _REVISED_REPORT_SLUG, 2, _REVISED_TEXT)
                _insert_report(connection, _OTHER_VERSION_REPORT_SLUG, 3, _FIRST_TEXT)
                _insert_report(
                    connection, _TWICE_REVISED_REPORT_SLUG, 4, _SECOND_REVISION_TEXT
                )
                _insert_report(connection, _RETURNED_REPORT_SLUG, 5, _FIRST_TEXT)
                # NOTE: 16:30 UTC on 9 December is 00:30 on 10 December in Singapore
                _insert_recheck(
                    connection,
                    recheck_run_id,
                    _REVISED_REPORT_SLUG,
                    "2026-12-08 12:00:00+00",
                    "NO_TEXT",
                    None,
                )
                _insert_recheck(
                    connection,
                    recheck_run_id,
                    _REVISED_REPORT_SLUG,
                    "2026-12-09 16:30:00+00",
                    "CHANGED",
                    _REVISED_TEXT,
                )
                _insert_recheck(
                    connection,
                    recheck_run_id,
                    _REVISED_REPORT_SLUG,
                    "2026-12-11 16:30:00+00",
                    "CHANGED",
                    _REVISED_TEXT,
                )
                _insert_recheck(
                    connection,
                    recheck_run_id,
                    _OTHER_VERSION_REPORT_SLUG,
                    "2026-12-09 16:30:00+00",
                    "CHANGED",
                    _REVISED_TEXT,
                )
                _insert_recheck(
                    connection,
                    recheck_run_id,
                    _TWICE_REVISED_REPORT_SLUG,
                    "2026-12-01 08:00:00+08",
                    "CHANGED",
                    _REVISED_TEXT,
                )
                _insert_recheck(
                    connection,
                    recheck_run_id,
                    _TWICE_REVISED_REPORT_SLUG,
                    "2026-12-05 08:00:00+08",
                    "CHANGED",
                    _SECOND_REVISION_TEXT,
                )
                _insert_recheck(
                    connection,
                    recheck_run_id,
                    _TWICE_REVISED_REPORT_SLUG,
                    "2026-12-07 08:00:00+08",
                    "CHANGED",
                    _SECOND_REVISION_TEXT,
                )
                _insert_recheck(
                    connection,
                    recheck_run_id,
                    _RETURNED_REPORT_SLUG,
                    "2026-12-02 08:00:00+08",
                    "CHANGED",
                    _REVISED_TEXT,
                )
                _insert_recheck(
                    connection,
                    recheck_run_id,
                    _RETURNED_REPORT_SLUG,
                    "2026-12-04 08:00:00+08",
                    "SAME",
                    _FIRST_TEXT,
                )
            yield
        finally:
            with writable_engine.begin() as connection:
                _delete_seeded_rows(connection)
    finally:
        writable_engine.dispose()


@pytest.mark.parametrize(
    ("report_slug", "text_change_found_date"),
    [
        (_UNCHECKED_REPORT_SLUG, None),
        (_REVISED_REPORT_SLUG, "2026-12-10"),
        (_OTHER_VERSION_REPORT_SLUG, None),
        (_TWICE_REVISED_REPORT_SLUG, "2026-12-05"),
        (_RETURNED_REPORT_SLUG, None),
    ],
    ids=[
        "never-rechecked",
        "revised-first-found-on-the-singapore-date",
        "changed-check-is-not-the-text-shown",
        "second-revision-dated-by-its-own-first-check",
        "returned-to-the-first-text",
    ],
)
@pytest.mark.usefixtures("seeded_reports")
def test_report_dates_the_text_shown_by_its_first_changed_check(
    api_client: TestClient,
    report_slug: str,
    text_change_found_date: Optional[str],
) -> None:
    response = api_client.get(f"/reports/{report_slug}")

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["text_change_found_date"] == text_change_found_date
