import re
from urllib.parse import quote

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session, col, select

from database.engine import engine
from database.report import Report
from database.report_asker import ReportAsker
from database.report_asker_repeat import ReportAskerRepeat
from enums import RepeatKind, ReportType
from schemas.report import AskerData, GetReportMatchedWordsResponse, GetReportResponse
from utils.report_slug import get_report_slug

pytestmark = pytest.mark.database

_MINIMUM_MATCHED_WORD_LENGTH = 4
_QUESTION_REPORT_SLUG = "oral-answer-3845"
_QUESTION_ASKER_PRINTED_NAMES = (
    "Mr Xie Yao Quan",
    "Ms Hazel Poa",
    "Mr Patrick Tay Teck Guan",
)


@pytest.fixture
def report_slug(api_client: TestClient) -> str:
    with Session(engine) as session:
        sitting_date = session.exec(
            select(Report.sitting_date).order_by(Report.sitting_date.desc()).limit(1)
        ).one()
    sitting = api_client.get(f"/sittings/{sitting_date.date().isoformat()}").json()
    return next(
        report["report_slug"]
        for report in sitting["reports"]
        if report["is_text_available"]
    )


def test_a_report_answers_200_with_its_shape(
    api_client: TestClient, report_slug: str
) -> None:
    response = api_client.get(f"/reports/{quote(report_slug, safe='')}")

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["cache-control"] == "public, max-age=3600"
    body = response.json()
    assert GetReportResponse.model_validate(body).model_dump(mode="json") == body
    assert body["report_slug"] == report_slug
    assert body["speeches"]


def test_a_parliamentary_question_answers_its_askers_in_order(
    api_client: TestClient,
) -> None:
    response = api_client.get(f"/reports/{_QUESTION_REPORT_SLUG}")

    assert response.status_code == status.HTTP_200_OK
    askers = [AskerData.model_validate(asker) for asker in response.json()["askers"]]
    assert (
        tuple(asker.printed_name for asker in askers) == _QUESTION_ASKER_PRINTED_NAMES
    )


def test_a_report_that_is_not_a_question_answers_no_askers(
    api_client: TestClient,
) -> None:
    with Session(engine) as session:
        motion_report_id = session.exec(
            select(Report.report_id)
            .where(Report.report_type == ReportType.MOTION)
            .limit(1)
        ).one()

    response = api_client.get(
        f"/reports/{quote(get_report_slug(motion_report_id), safe='')}"
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["askers"] == []


def test_report_matched_words_answer_200_with_their_shape(
    api_client: TestClient, report_slug: str
) -> None:
    report_url = f"/reports/{quote(report_slug, safe='')}"
    title = api_client.get(report_url).json()["title"]
    matched_word = re.findall(rf"[A-Za-z]{{{_MINIMUM_MATCHED_WORD_LENGTH},}}", title)[0]

    response = api_client.get(f"{report_url}/matched-words", params={"q": matched_word})

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["cache-control"] == "public, max-age=3600"
    body = response.json()
    assert (
        GetReportMatchedWordsResponse.model_validate(body).model_dump(mode="json")
        == body
    )


def test_a_question_the_record_repeats_keeps_its_asker_and_names_where_it_counts(
    api_client: TestClient,
) -> None:
    with Session(engine) as session:
        repeat_row = session.exec(
            select(ReportAsker.report_id, ReportAskerRepeat.kept_report_id)
            .join(
                ReportAskerRepeat,
                col(ReportAskerRepeat.report_asker_id) == col(ReportAsker.id),
            )
            .where(col(ReportAsker.speaker_id).is_not(None))
            .limit(1)
        ).first()
        if repeat_row is None:
            pytest.skip("report_asker_repeat holds no rows on this database.")
        repeated_report_id, kept_report_id = repeat_row
        repeated_report_slug = get_report_slug(
            session.exec(
                select(Report.report_id).where(Report.id == repeated_report_id)
            ).one()
        )
        kept_report_slug = get_report_slug(
            session.exec(
                select(Report.report_id).where(Report.id == kept_report_id)
            ).one()
        )

    response = api_client.get(f"/reports/{quote(repeated_report_slug, safe='')}")

    assert response.status_code == status.HTTP_200_OK
    askers = [AskerData.model_validate(asker) for asker in response.json()["askers"]]
    assert any(
        kept_report_slug in [repeat.report_slug for repeat in asker.repeat_of]
        for asker in askers
    )


def test_a_report_that_continues_a_question_is_listed_by_the_report_that_keeps_it(
    api_client: TestClient,
) -> None:
    with Session(engine) as session:
        continued_row = session.exec(
            select(ReportAsker.report_id, ReportAskerRepeat.kept_report_id)
            .join(
                ReportAskerRepeat,
                col(ReportAskerRepeat.report_asker_id) == col(ReportAsker.id),
            )
            .where(ReportAskerRepeat.kind == RepeatKind.CONTINUED)
            .limit(1)
        ).first()
        if continued_row is None:
            pytest.skip("report_asker_repeat holds no CONTINUED rows on this database.")
        continued_report_id, kept_report_id = continued_row
        continued_report_slug = get_report_slug(
            session.exec(
                select(Report.report_id).where(Report.id == continued_report_id)
            ).one()
        )
        kept_report_slug = get_report_slug(
            session.exec(
                select(Report.report_id).where(Report.id == kept_report_id)
            ).one()
        )

    response = api_client.get(f"/reports/{quote(kept_report_slug, safe='')}")

    assert response.status_code == status.HTTP_200_OK
    assert continued_report_slug in [
        continued_report["report_slug"]
        for continued_report in response.json()["continued_reports"]
    ]
