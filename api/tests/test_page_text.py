import json
import logging
import re
from datetime import date
from pathlib import Path
from typing import Callable, Optional

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from pydantic import BaseModel
from sqlalchemy.exc import OperationalError
from sqlmodel import Session
from starlette.applications import Starlette
from starlette.routing import Mount

from enums import (
    BillStage,
    BudgetSide,
    MinutesStatus,
    PreviewType,
    ReportLinkRelation,
    ReportType,
    SearchSort,
)
from exceptions.legislative_assembly import LegislativeAssemblyNotFoundException
from exceptions.person import PersonNotFoundException
from exceptions.report import ReportNotFoundException, ReportTakenDownException
from exceptions.search import (
    SearchBusyException,
    SearchConstituencyNotFoundException,
    SearchTimedOutException,
)
from exceptions.sitting import SittingNotFoundException
from middleware import frontend, page_text
from schemas.act import ActSummaryData, GetActResponse, GetAllActsResponse
from schemas.budget import (
    BudgetDebateData,
    BudgetHeadData,
    BudgetHeadSectionData,
    BudgetHeadSpeakerData,
    BudgetOfficeHolderData,
    BudgetStatementData,
    BudgetSubjectData,
    BudgetSubjectRaiserData,
    BudgetSupplyBillData,
    BudgetTotalData,
    BudgetUnnamedHeadsData,
    BudgetVoteData,
    BudgetVoteOnAccountData,
    GetAllBudgetsResponse,
    GetBudgetHeadResponse,
    GetBudgetResponse,
)
from schemas.coverage import GetCoverageResponse
from schemas.minutes import GetAllMinutesResponse, MinutesData
from schemas.parliament import (
    GetAllParliamentsResponse,
    LegislativeAssemblyData,
    ParliamentData,
)
from schemas.person import (
    GetAllPersonsResponse,
    GetPersonReportsResponse,
    GetPersonResponse,
    MembershipData,
    PersonData,
    PersonMembershipData,
    PersonReportData,
)
from schemas.preview import PreviewData
from schemas.report import GetReportResponse, SpeechData
from schemas.report_link import (
    GetReportLinksResponse,
    ReportLinkData,
    ReportLinkLineData,
)
from schemas.search import (
    ReportMatchData,
    ReportWordsMatchData,
    SearchReportMatchesResponse,
    SearchReportsResponse,
    SearchSpeechesResponse,
    SpeechMatchData,
)
from schemas.sitting import (
    GetAllSittingsResponse,
    GetSittingResponse,
    SittingData,
    SittingPersonData,
    SittingReportData,
    SittingReportPeopleData,
)
from services import act as act_service
from services import budget as budget_service
from services import coverage as coverage_service
from services import minutes as minutes_service
from services import parliament as parliament_service
from services import person as person_service
from services import preview as preview_service
from services import report as report_service
from services import search as search_service
from services import sitting as sitting_service
from settings import settings

_REPO_ROOT = Path(__file__).resolve().parents[2]
_ROOT_CONTENTS = re.compile(r'<div id="root">(.*)</div>', re.DOTALL)
_STRUCTURED_DATA = re.compile(r'<script type="application/ld\+json">(.*?)</script>')
_EMPTY_ROOT = '<div id="root"></div>'
_BROWSER_HEADERS = {"Sec-Fetch-Dest": "document"}
_CRAWLER_HEADERS: dict[str, str] = {}
_BROWSER_USER_AGENTS = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64; rv:146.0) Gecko/20100101 Firefox/146.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.1 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 11; CUBOT NOTE 20) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36",
)
_CRAWLER_USER_AGENTS = (
    "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Googlebot/2.1; +http://www.google.com/bot.html) Chrome/143.0.0.0 Safari/537.36",
    "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm) Chrome/143.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15 (Applebot/0.1; +http://www.apple.com/go/applebot)",
    "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
    "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; MistralAI-User/1.0; +https://docs.mistral.ai/robots)",
    "Mozilla/5.0 (compatible; Google-InspectionTool/1.0)",
)
_LEGISLATIVE_ASSEMBLY_1955_LABEL = "Legislative Assembly (1955 to 1959)"
_LEGISLATIVE_ASSEMBLY_1959_LABEL = "Legislative Assembly (1959 to 1963)"
_LEGISLATIVE_ASSEMBLY_1963_LABEL = "Legislative Assembly (1963 to 1965)"


def _get_report_preview() -> PreviewData:
    return PreviewData(
        title="Bill, 1 January 2020",
        description="A report.",
        preview_type=PreviewType.ARTICLE,
        path="/reports/bill-818",
        is_found=True,
        report_title="Bill",
        person_name="",
        ministry_feed_title="",
        sitting_date=date(2020, 1, 1),
    )


def _get_speech(ordinal: int, speaker_label: str, transcript: str) -> SpeechData:
    return SpeechData(
        ordinal=ordinal,
        speaker_label=speaker_label,
        language_note=None,
        transcript=transcript,
        kind=None,
        person_id=None,
        person_slug="",
        person_name="",
        is_shared_role_credit=False,
        anchor="",
        column_start=None,
        column_note=None,
        column_suggested=None,
    )


def _get_report(title: str, speeches: list[SpeechData]) -> GetReportResponse:
    return GetReportResponse(
        report_slug="bill-818",
        title=title,
        subtitle="Second Reading",
        report_type="bill",
        parliament_number=14,
        volume_number=95,
        sitting_number=1,
        sitting_date=date(2020, 1, 1),
        official_record_url="https://sprs.parl.gov.sg/",
        is_text_available=True,
        speeches=speeches,
        askers=[],
        continued_reports=[],
        speech_link=None,
        text_change_found_date=None,
        referenced_written_answer=None,
        referencing_oral_answer=None,
        previous_report=None,
        next_report=None,
        bill=None,
        debate_reports=None,
        division_notes=[],
        divisions=[],
        divisions_without_names=[],
        pictures=[],
        budget_financial_year=None,
        budget_head_code=None,
        column_start=None,
        column_end=None,
    )


def _get_site_client(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    preview: PreviewData,
    site_url: Optional[str],
) -> TestClient:
    (tmp_path / "index.html").write_text(
        "<html><head><!--preview-tags--><title>Open Hansard</title>"
        f"<!--/preview-tags--></head><body>{_EMPTY_ROOT}</body></html>"
    )
    monkeypatch.setattr(
        frontend, "_get_page_preview", lambda path, ordinal, anchor: preview
    )
    return TestClient(
        Starlette(
            routes=[
                Mount("/", frontend.FrontendFiles(tmp_path, site_url), name="frontend")
            ]
        )
    )


def _get_client(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, preview: PreviewData
) -> TestClient:
    return _get_site_client(tmp_path, monkeypatch, preview, None)


def _get_root_contents(page_html: str) -> str:
    match = _ROOT_CONTENTS.search(page_html)
    assert match is not None
    return match.group(1)


def _fail_if_report_is_read(
    report_slug: str,
    speech_ordinal: object,
    speech_anchor: object,
    session: Session,
) -> GetReportResponse:
    raise AssertionError("the report should not be read")


def _fail_if_sitting_is_read(
    sitting_date: date, session: Session
) -> GetSittingResponse:
    raise AssertionError("the sitting should not be read")


def _fail_if_person_is_read(person_id: int, session: Session) -> GetPersonResponse:
    raise AssertionError("the person should not be read")


@pytest.mark.parametrize(
    ("query", "headers"),
    [
        ("", _CRAWLER_HEADERS),
        ("?s=2&q=and+so", _CRAWLER_HEADERS),
        *[
            ("", {**_BROWSER_HEADERS, "User-Agent": user_agent})
            for user_agent in _CRAWLER_USER_AGENTS
        ],
    ],
)
def test_a_report_page_carries_its_title_date_speakers_and_paragraphs(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    query: str,
    headers: dict[str, str],
) -> None:
    report = _get_report(
        "SUPPLY BILL",
        [
            _get_speech(1, "Mr Speaker", "Order. Second Reading."),
            _get_speech(2, "Mr Tan", "Sir, I beg to move."),
            _get_speech(3, "Mr Tan", "And so  the *Bill* stands."),
            _get_speech(5, "", "(Applause)"),
        ],
    )
    monkeypatch.setattr(
        report_service, "get_report", lambda slug, ordinal, anchor, session: report
    )
    client = _get_client(tmp_path, monkeypatch, _get_report_preview())

    response = client.get(f"/reports/bill-818{query}", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    assert _get_root_contents(response.text).split("\n") == [
        "<main data-page-text>",
        "<h1>SUPPLY BILL</h1>",
        "<p>Second Reading</p>",
        '<p><time datetime="2020-01-01">1 January 2020</time></p>',
        "<p>Singapore Parliamentary Debates, Official Report (1 January 2020) "
        "vol 95. The record gives no column numbers for this report.</p>",
        '<p>Source: <a href="https://sprs.parl.gov.sg/">'
        "Parliament of Singapore, Official Report, 1 January 2020</a>. "
        "Not an official Parliament site.</p>",
        '<p id="s1"><strong>Mr Speaker</strong>: Order. Second Reading.</p>',
        '<p id="s2"><strong>Mr Tan</strong>: Sir, I beg to move.</p>',
        '<p id="s3">And so  the *Bill* stands.</p>',
        '<p id="s5">(Applause)</p>',
        "</main>",
    ]


@pytest.mark.parametrize(
    ("budget_head_code", "expected_links"),
    [("V", ['<p><a href="/budgets/2026/head-v">Debate overview</a></p>']), (None, [])],
)
def test_a_debate_on_a_budget_head_links_its_overview(
    budget_head_code: Optional[str], expected_links: list[str]
) -> None:
    report = _get_report("MINISTRY OF LAW", []).model_copy(
        update={"budget_financial_year": 2026, "budget_head_code": budget_head_code}
    )

    lines = page_text._get_report_html(report, []).split("\n")

    assert [line for line in lines if "/budgets/" in line] == expected_links


def test_report_text_is_escaped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    report = _get_report(
        "<script>alert(1)</script>",
        [_get_speech(1, 'Mr "A" & B', "1 < 2 & </div><style>p{}</style>")],
    )
    monkeypatch.setattr(
        report_service, "get_report", lambda slug, ordinal, anchor, session: report
    )
    client = _get_client(tmp_path, monkeypatch, _get_report_preview())

    root_contents = _get_root_contents(client.get("/reports/bill-818").text)

    assert "<script" not in root_contents
    assert "<style" not in root_contents
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in root_contents
    assert (
        "<strong>Mr &quot;A&quot; &amp; B</strong>: "
        "1 &lt; 2 &amp; &lt;/div&gt;&lt;style&gt;p{}&lt;/style&gt;"
    ) in root_contents


def _get_report_link(
    relation: ReportLinkRelation, report_slug: str, title: str
) -> ReportLinkData:
    return ReportLinkData(
        relation=relation,
        report_slug=report_slug,
        title=title,
        subtitle="",
        report_type="clarification",
        sitting_date=date(2020, 2, 3),
        printed_citation="",
    )


def _get_report_link_line(
    relation: ReportLinkRelation, report_slug: str, title: str
) -> ReportLinkLineData:
    return ReportLinkLineData(relation=relation, report_slug=report_slug, title=title)


def _get_report_header_root_lines(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    report_type: str,
    links: list[ReportLinkData],
) -> list[str]:
    report = _get_report("A REPORT", []).model_copy(update={"report_type": report_type})
    monkeypatch.setattr(settings, "is_report_link_endpoints_enabled", True)
    monkeypatch.setattr(
        report_service, "get_report", lambda slug, ordinal, anchor, session: report
    )
    monkeypatch.setattr(
        report_service,
        "get_report_links",
        lambda slug, session: GetReportLinksResponse(links=links),
    )
    client = _get_client(tmp_path, monkeypatch, _get_report_preview())

    return _get_root_contents(client.get("/reports/bill-818").text).split("\n")


def test_a_question_report_prints_its_cited_reports_and_correction_lines_under_the_citation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    links = [
        _get_report_link(ReportLinkRelation.CORRECTED_BY, "clarification-9", "FIX <1>"),
        _get_report_link(ReportLinkRelation.CONTINUES, "motion-93", "EARLIER DEBATE"),
        _get_report_link(ReportLinkRelation.REFERS_TO, "oral-answer-4224", "Reply"),
        _get_report_link(
            ReportLinkRelation.REFERS_TO_CORRECTED_BY, "statement-3051", "Reply fix"
        ),
        _get_report_link(ReportLinkRelation.REFERS_TO, "oral-answer-4230", "Reply 2"),
    ]

    root_lines = _get_report_header_root_lines(
        tmp_path, monkeypatch, ReportType.ORAL_ANSWER, links
    )

    assert root_lines[4:9] == [
        "<p>Singapore Parliamentary Debates, Official Report (1 January 2020) "
        "vol 95. The record gives no column numbers for this report.</p>",
        '<p>Answered in <a href="/reports/oral-answer-4224">Reply</a></p>',
        "<p>That report corrected by "
        '<a href="/reports/statement-3051">Reply fix</a></p>',
        '<p>Answered in <a href="/reports/oral-answer-4230">Reply 2</a></p>',
        '<p>Corrected by <a href="/reports/clarification-9">FIX &lt;1&gt;</a></p>',
    ]
    assert root_lines[9].startswith("<p>Source: ")
    assert "EARLIER DEBATE" not in "".join(root_lines)


def test_a_report_that_is_not_a_question_prints_only_its_correction_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    links = [
        _get_report_link(ReportLinkRelation.REFERS_TO, "oral-answer-4224", "Reply"),
        _get_report_link(ReportLinkRelation.CORRECTED_BY, "clarification-9", "Fix"),
        _get_report_link(ReportLinkRelation.CORRECTS, "bill-1", "An older bill"),
    ]

    root_lines = _get_report_header_root_lines(
        tmp_path, monkeypatch, ReportType.BILL, links
    )

    assert root_lines[5] == (
        '<p>Corrected by <a href="/reports/clarification-9">Fix</a></p>'
    )
    assert root_lines[6].startswith("<p>Source: ")
    assert "Answered in" not in "".join(root_lines)
    assert "Corrects" not in "".join(root_lines)


@pytest.mark.parametrize(
    ("column_start", "column_end", "columns"),
    [(22, 78, "cols 22\u201378"), (61, 61, "col 61")],
)
def test_a_report_page_cites_its_column_range(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    column_start: int,
    column_end: int,
    columns: str,
) -> None:
    monkeypatch.setattr(
        report_service,
        "get_report",
        lambda slug, ordinal, anchor, session: _get_report("A REPORT", []).model_copy(
            update={"column_start": column_start, "column_end": column_end}
        ),
    )
    client = _get_client(tmp_path, monkeypatch, _get_report_preview())

    response = client.get("/reports/bill-818")

    assert (
        "<p>Singapore Parliamentary Debates, Official Report (1 January 2020) "
        f"vol 95 at {columns}</p>"
    ) in _get_root_contents(response.text).split("\n")


def test_a_report_page_reads_no_links_while_the_link_endpoints_are_off(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail_if_links_are_read(
        report_slug: str, session: Session
    ) -> GetReportLinksResponse:
        raise AssertionError("the links should not be read")

    monkeypatch.setattr(settings, "is_report_link_endpoints_enabled", False)
    monkeypatch.setattr(
        report_service,
        "get_report",
        lambda slug, ordinal, anchor, session: _get_report("A REPORT", []),
    )
    monkeypatch.setattr(report_service, "get_report_links", fail_if_links_are_read)
    client = _get_client(tmp_path, monkeypatch, _get_report_preview())

    response = client.get("/reports/bill-818")

    assert "<h1>A REPORT</h1>" in _get_root_contents(response.text)


@pytest.mark.parametrize(
    ("error", "headers", "status_code"),
    [
        (ReportTakenDownException, _CRAWLER_HEADERS, status.HTTP_200_OK),
        (ReportNotFoundException, _CRAWLER_HEADERS, status.HTTP_200_OK),
        (
            OperationalError("SELECT 1", {}, Exception("connection refused")),
            _BROWSER_HEADERS,
            status.HTTP_200_OK,
        ),
        (
            OperationalError("SELECT 1", {}, Exception("connection refused")),
            _CRAWLER_HEADERS,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        ),
    ],
)
def test_a_report_that_cannot_be_shown_leaves_the_root_empty(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    error: Exception,
    headers: dict[str, str],
    status_code: int,
) -> None:
    def raise_error(
        report_slug: str,
        speech_ordinal: object,
        speech_anchor: object,
        session: Session,
    ) -> GetReportResponse:
        raise error

    monkeypatch.setattr(report_service, "get_report", raise_error)
    client = _get_client(tmp_path, monkeypatch, _get_report_preview())

    response = client.get("/reports/bill-818", headers=headers)

    assert response.status_code == status_code
    assert _EMPTY_ROOT in response.text


def test_a_503_sent_to_a_crawler_is_logged_with_the_path_and_the_database_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    def raise_error(
        report_slug: str,
        speech_ordinal: object,
        speech_anchor: object,
        session: Session,
    ) -> GetReportResponse:
        raise OperationalError(
            "SELECT secret", {"token": "hidden"}, Exception("statement timeout")
        )

    monkeypatch.setattr(report_service, "get_report", raise_error)
    client = _get_client(tmp_path, monkeypatch, _get_report_preview())
    caplog.set_level(logging.WARNING, logger=frontend.logger.name)

    client.get("/reports/bill-818", headers=_BROWSER_HEADERS)
    assert caplog.messages == []
    client.get("/reports/bill-818", headers=_CRAWLER_HEADERS)

    assert caplog.messages == [
        "crawler 503 path=/reports/bill-818 error=OperationalError"
        " message=statement timeout"
    ]


def test_a_report_whose_preview_cannot_be_read_answers_503_to_a_crawler_and_200_to_a_browser(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def raise_error(
        path: str,
        speech_ordinal_text: Optional[str],
        speech_anchor_text: Optional[str],
        session: Session,
    ) -> PreviewData:
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    (tmp_path / "index.html").write_text(
        "<html><head><!--preview-tags--><title>Open Hansard</title>"
        f"<!--/preview-tags--></head><body>{_EMPTY_ROOT}</body></html>"
    )
    monkeypatch.setattr(preview_service, "get_preview", raise_error)
    client = TestClient(
        Starlette(
            routes=[Mount("/", frontend.FrontendFiles(tmp_path, None), name="frontend")]
        )
    )

    crawler_response = client.get("/reports/bill-818", headers=_CRAWLER_HEADERS)
    browser_response = client.get("/reports/bill-818", headers=_BROWSER_HEADERS)

    assert crawler_response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert _EMPTY_ROOT in crawler_response.text
    assert browser_response.status_code == status.HTTP_200_OK
    assert (
        f"<title>{preview_service.get_default_preview().title}</title>"
        in browser_response.text
    )


@pytest.mark.parametrize(
    ("path", "preview", "headers"),
    [
        ("/reports/bill-1", preview_service.get_not_found_preview(), _CRAWLER_HEADERS),
        ("/reports/bill-1", preview_service.get_default_preview(), _CRAWLER_HEADERS),
        ("/people/1-tan", preview_service.get_not_found_preview(), _CRAWLER_HEADERS),
        (
            "/sittings/2020-01-01",
            preview_service.get_not_found_preview(),
            _CRAWLER_HEADERS,
        ),
        ("/acts/MDA1973", preview_service.get_not_found_preview(), _CRAWLER_HEADERS),
        ("/search", preview_service.get_default_preview(), _CRAWLER_HEADERS),
        ("/design", preview_service.get_default_preview(), _CRAWLER_HEADERS),
        ("/", preview_service.get_default_preview(), _BROWSER_HEADERS),
        ("/reports/bill-818", _get_report_preview(), _BROWSER_HEADERS),
        ("/people/1-tan", preview_service.get_default_preview(), _BROWSER_HEADERS),
        (
            "/sittings/2020-01-01",
            preview_service.get_default_preview(),
            _BROWSER_HEADERS,
        ),
    ],
)
def test_a_browser_and_a_page_that_is_not_a_found_report_or_home_get_no_text(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    preview: PreviewData,
    headers: dict[str, str],
) -> None:
    monkeypatch.setattr(report_service, "get_report", _fail_if_report_is_read)
    monkeypatch.setattr(sitting_service, "get_sitting", _fail_if_sitting_is_read)
    monkeypatch.setattr(person_service, "get_person", _fail_if_person_is_read)
    client = _get_client(tmp_path, monkeypatch, preview)

    response = client.get(path, headers=headers)

    assert _EMPTY_ROOT in response.text


def _get_legislative_assembly(
    election_year: int, first_sitting_date: date, last_sitting_date: date
) -> LegislativeAssemblyData:
    return LegislativeAssemblyData(
        election_year=election_year,
        polling_day=first_sitting_date,
        first_sitting_date=first_sitting_date,
        last_sitting_date=last_sitting_date,
        sitting_count=1,
        report_count=1,
        text_report_count=1,
    )


def _get_legislative_assemblies() -> list[LegislativeAssemblyData]:
    return [
        _get_legislative_assembly(1955, date(1955, 4, 22), date(1959, 3, 19)),
        _get_legislative_assembly(1959, date(1959, 7, 1), date(1963, 8, 1)),
        _get_legislative_assembly(1963, date(1963, 10, 22), date(1965, 6, 16)),
    ]


def _get_all_parliaments_response(
    parliaments: list[ParliamentData],
) -> GetAllParliamentsResponse:
    return GetAllParliamentsResponse(
        parliaments=parliaments, legislative_assemblies=_get_legislative_assemblies()
    )


def _get_parliament(parliament_number: int) -> ParliamentData:
    return ParliamentData(
        parliament_number=parliament_number,
        sitting_count=1,
        report_count=1,
        text_report_count=1,
        first_sitting_date=date(2020, 1, 1),
        last_sitting_date=date(2020, 1, 1),
    )


def _get_sitting(sitting_date: date) -> SittingData:
    return SittingData(
        sitting_date=sitting_date,
        parliament_number=15,
        legislative_assembly_election_year=None,
        volume_number=96,
        sitting_number=1,
        session_number=1,
        report_count=1,
        written_answer_count=0,
        written_statement_count=0,
        chamber_titles=[],
    )


@pytest.mark.parametrize(
    ("site_url", "search_example_url"),
    [
        (
            "https://hansard.example.sg/",
            "https://hansard.example.sg/search?q=your+words",
        ),
        (None, "/search?q=your+words"),
    ],
)
def test_the_home_page_links_parliaments_people_and_recent_sittings(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    site_url: Optional[str],
    search_example_url: str,
) -> None:
    monkeypatch.setattr(settings, "site_url", site_url)

    def get_all_sittings(
        parliament_number: int,
        year: Optional[int],
        assembly_election_year: Optional[int],
        session: Session,
    ) -> GetAllSittingsResponse:
        assert parliament_number == 15
        return GetAllSittingsResponse(
            sittings=[_get_sitting(date(2026, 10, day)) for day in range(1, 8)]
        )

    monkeypatch.setattr(
        parliament_service,
        "get_all_parliaments",
        lambda session: _get_all_parliaments_response(
            [_get_parliament(0), _get_parliament(15)]
        ),
    )
    monkeypatch.setattr(sitting_service, "get_all_sittings", get_all_sittings)
    home_preview = PreviewData(
        title="Open Hansard",
        description="Singapore's Hansard & more.",
        preview_type=PreviewType.WEBSITE,
        path="/",
        is_found=True,
        report_title="",
        person_name="",
        ministry_feed_title="",
        sitting_date=None,
    )
    client = _get_client(tmp_path, monkeypatch, home_preview)

    root_contents = _get_root_contents(client.get("/").text)

    assert root_contents.split("\n") == [
        "<main data-page-text>",
        "<h1>Open Hansard</h1>",
        "<p>An unofficial archive of debates, questions, votes, and attendance in "
        "Parliament.</p>",
        f"<p>Search: {search_example_url}</p>",
        '<form method="get" action="/search"><label>Search words '
        '<input type="search" name="q"></label> <button type="submit">Search</button>'
        "</form>",
        '<p><a href="/people">Members of Parliament</a></p>',
        '<p><a href="/acts">Acts</a></p>',
        '<p><a href="/ministries">Ministries</a></p>',
        '<p><a href="/organisations">Organisations</a></p>',
        '<p><a href="/about/ai-assistants">AI assistants</a></p>',
        '<p><a href="/api/docs">API</a></p>',
        "<h2>Parliaments</h2>",
        "<ul>",
        f'<li><a href="/sittings?assembly=1955">{_LEGISLATIVE_ASSEMBLY_1955_LABEL}</a></li>',
        f'<li><a href="/sittings?assembly=1959">{_LEGISLATIVE_ASSEMBLY_1959_LABEL}</a></li>',
        f'<li><a href="/sittings?assembly=1963">{_LEGISLATIVE_ASSEMBLY_1963_LABEL}</a></li>',
        '<li><a href="/sittings?parliament=15">Parliament 15</a></li>',
        "</ul>",
        "<h2>Recent sittings</h2>",
        "<ul>",
        '<li><a href="/sittings/2026-10-07">7 October 2026</a></li>',
        '<li><a href="/sittings/2026-10-06">6 October 2026</a></li>',
        '<li><a href="/sittings/2026-10-05">5 October 2026</a></li>',
        '<li><a href="/sittings/2026-10-04">4 October 2026</a></li>',
        '<li><a href="/sittings/2026-10-03">3 October 2026</a></li>',
        "</ul>",
        "</main>",
    ]


@pytest.mark.parametrize(
    ("headers", "status_code"),
    [
        (_BROWSER_HEADERS, status.HTTP_200_OK),
        (_CRAWLER_HEADERS, status.HTTP_503_SERVICE_UNAVAILABLE),
    ],
)
def test_a_database_failure_leaves_the_home_root_empty(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    headers: dict[str, str],
    status_code: int,
) -> None:
    def raise_error(session: Session) -> GetAllParliamentsResponse:
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    monkeypatch.setattr(parliament_service, "get_all_parliaments", raise_error)
    client = _get_client(tmp_path, monkeypatch, preview_service.get_default_preview())

    response = client.get("/", headers=headers)

    assert response.status_code == status_code
    assert _EMPTY_ROOT in response.text


def test_the_acts_page_says_what_the_list_of_acts_no_longer_in_force_lacks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        act_service,
        "get_all_acts",
        lambda session: GetAllActsResponse(
            acts=[
                ActSummaryData(sso_code="A", title="Current Act", repeal_status=None),
                ActSummaryData(sso_code="B", title="Old Act", repeal_status="Repealed"),
            ]
        ),
    )
    client = _get_client(tmp_path, monkeypatch, preview_service.get_default_preview())

    root_contents = _get_root_contents(client.get("/acts").text)

    assert root_contents.split("\n") == [
        "<main data-page-text>",
        "<h1>Acts</h1>",
        "<h2>Current (1)</h2>",
        "<ul>",
        '<li><a href="/acts/A">Current Act</a></li>',
        "</ul>",
        "<h2>No longer in force (1)</h2>",
        "<ul>",
        '<li><a href="/acts/B">Old Act</a></li>',
        "</ul>",
        "<p>Some older laws are missing here, mostly because the archive has no "
        "Bill for them. Laws that stopped being in force after 23 December 2026 "
        "aren&#x27;t listed.</p>",
        "</main>",
    ]


def test_the_coverage_page_gives_the_counts_in_four_languages_and_its_links(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    coverage = GetCoverageResponse(
        report_count=46963,
        speech_count=1119813,
        linked_speech_count=1005692,
        person_count=573,
        sitting_count=1760,
        first_sitting_date=date(1955, 4, 22),
        last_sitting_date=date(2026, 8, 4),
        attendance_last_sitting_date=date(2026, 8, 4),
        attribution=None,
    )
    monkeypatch.setattr(settings, "contact_email", "contact@openhansard.sg")
    monkeypatch.setattr(
        coverage_service,
        "get_coverage",
        lambda session, refresh_run_session: coverage,
    )
    client = _get_client(tmp_path, monkeypatch, preview_service.get_default_preview())

    lines = _get_root_contents(client.get("/about/coverage").text).split("\n")

    assert lines[:5] == [
        "<main data-page-text>",
        "<h1>What the archive covers</h1>",
        "<p>The archive covers debates of the Legislative Assembly and "
        "Parliament from 22 April 1955 to 4 August 2026. It copies text from "
        "Parliament&#x27;s Official Report, the written record Parliament "
        "publishes on its website.</p>",
        "<p>The archive does not include debates of the Legislative Council "
        "(1948 to 1955).</p>",
        "<p>It also leaves out debates of Malaysia&#x27;s House of "
        "Representatives (1963 to 1965), where fifteen Legislative Assembly "
        "members sat during those years. Those debates are in "
        "Malaysia&#x27;s Official Report.</p>",
    ]
    assert [line for line in lines if line.startswith("<h2")] == [
        '<h2 id="counts">What the archive holds</h2>',
        '<h2 id="text-gathered">How the archive was made</h2>',
        '<h2 id="attribution">How accurate it is</h2>',
        '<h2 id="gaps">What&#x27;s missing or could be wrong</h2>',
        '<h2 id="terms">Terms</h2>',
    ]
    assert [line for line in lines if line.startswith("<h3")] == [
        '<h3 id="record">The record</h3>',
        '<h3 id="people">People</h3>',
        '<h3 id="acts">Acts</h3>',
        '<h3 id="questions">Questions</h3>',
        '<h3 id="bills-and-money">Bills and Budget</h3>',
        '<h3 id="statements">Statements</h3>',
        '<h3 id="proceedings">Proceedings and occasions</h3>',
    ]
    assert not any("/about/coverage/methods" in line for line in lines)
    assert (
        "<p>The archive includes 46,963 reports from 1,760 sittings, 1,119,813 "
        "paragraphs, and 573 people. It credits about 90% of these "
        "paragraphs to a named person.</p>"
    ) in lines
    assert (
        '<p>The archive copies its text from the <a href="https://sprs.parl.gov.sg/'
        'search/">Official Report</a>. The archive splits the text at each speaker '
        "heading so you can search individual speeches.</p>"
    ) in lines
    assert (
        "<p>AI models compared random paragraphs with Parliament&#x27;s text. In "
        "reports from 1955 to 2011, 0.07% of paragraphs had words under the wrong "
        "name, lost or repeated text, or events in the chamber shown as speech. "
        "Another 0.96% were cut in two or had words split or joined. For 2011 to "
        "2025, the figures were 0.02% and 0.03%. The checks found none of these in "
        "the current Parliament.</p>"
    ) in lines
    division_line = lines.index('<dt id="division">Recorded vote</dt>')
    assert lines[division_line + 1] == "<dd>Parliament calls this a division.</dd>"
    assert (
        "<p>These are the archive&#x27;s words for its records and its 23 types of "
        "report.</p>"
    ) in lines
    assert '<dt id="membership">Membership</dt>' in lines
    assert '<dt id="parliamentary-question">Parliamentary question (PQ)</dt>' in lines
    assert '<dt id="speaker">Presiding officer&#x27;s statement</dt>' in lines
    assert (
        "<p>Most gaps and errors are in reports from before 10 September 2012. "
        "Some have missing text, or words joined with no space so a search can "
        'miss them. See the <a href="https://github.com/openhansard/hansard/blob/'
        'master/docs/checks-and-gaps.md">full list of checks and known gaps</a>.</p>'
    ) in lines
    assert lines[-4:] == [
        "<p>Last revised 25 December 2026.</p>",
        '<p>To report an error, email <!--email_off--><a href="mailto:contact@'
        'openhansard.sg">contact@openhansard.sg</a><!--/email_off-->.</p>',
        '<p><a href="/support">Support the site</a></p>',
        "</main>",
    ]


_POLICIES_EMAIL_LINK = (
    '<!--email_off--><a href="mailto:contact@openhansard.sg">contact@openhansard.sg'
    "</a><!--/email_off-->"
)
_POLICIES_SECTION_HEADINGS = (
    "<h2>Why I built it</h2>",
    "<h2>Leaving the conclusions to you</h2>",
    "<h2>Parliament's text</h2>",
    "<h2>Names, constituencies, and parties</h2>",
    "<h2>Errors and corrections</h2>",
    "<h2>Citing the record</h2>",
    "<h2>Linking to the site</h2>",
    "<h2>Removing a report</h2>",
    "<h2>Automated access</h2>",
    "<h2>Who runs the site</h2>",
    "<h2>Accessibility</h2>",
    "<h2>Privacy</h2>",
)


def test_the_policies_page_gives_each_section_and_the_lines_that_name_the_address(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "contact_email", "contact@openhansard.sg")
    monkeypatch.setattr(
        settings, "goatcounter_site_url", "https://example.goatcounter.com"
    )
    client = _get_client(tmp_path, monkeypatch, preview_service.get_default_preview())

    lines = _get_root_contents(client.get("/about/policies").text).split("\n")

    assert lines[:2] == ["<main data-page-text>", "<h1>Policies</h1>"]
    assert lines[-1] == "</main>"
    assert [line for line in lines if line.startswith("<h")] == [
        "<h1>Policies</h1>",
        *_POLICIES_SECTION_HEADINGS,
    ]
    assert (
        "<p>I built the site to read what Members of Parliament (MPs) have said over "
        "the years. I wanted to know for myself whether they still stood by words from ten or "
        "twenty years ago, whether their views had changed, and which issues they "
        "cared about most.</p>"
    ) in lines
    assert (
        "<p>I fix errors anywhere on the site. Within 2 working days of you "
        "reporting an error, I&#x27;ll fix it or hide the affected content "
        "until it&#x27;s fixed. I leave errors in Parliament&#x27;s own text "
        "unchanged.</p>"
    ) in lines
    assert (
        '<p>The <a href="https://github.com/openhansard/hansard/blob/master/docs/'
        'corrections.md">corrections log</a> lists every fix to the archive. '
        '<a href="/about/coverage#attribution">Coverage</a> shows how often random checks '
        "found mistakes and what is known to be missing.</p>"
    ) in lines
    assert (
        "<p>To report an error, use &quot;Report an error&quot; on the relevant page, "
        '<a href="https://github.com/openhansard/hansard/issues/new?template=report-an-'
        'error.yml">open a public issue on GitHub</a>, or email '
        f"{_POLICIES_EMAIL_LINK}.</p>"
    ) in lines
    assert (
        "<p>For court documents, include the column number as printed in the "
        '<a href="https://sprs.parl.gov.sg/search/">Official Report</a>, where one '
        "exists. Reports after 10 March 2011 have no column numbers. From October "
        "2011 to November 2016, the record prints page numbers instead, which this "
        "site doesn&#x27;t show.</p>"
    ) in lines
    assert (
        "<p>Anyone can ask me to remove a report. Email "
        f"{_POLICIES_EMAIL_LINK} with the report&#x27;s address and tell me who you "
        "are.</p>"
    ) in lines
    assert any(
        "within 2 working days without asking for a reason" in line for line in lines
    )
    assert (
        "<p>Removing a report here doesn&#x27;t remove Parliament&#x27;s copy. Its "
        "page will say &quot;Report removed&quot;. The report will disappear from "
        "search and from the pages of the people who spoke in it.</p>"
    ) in lines
    assert (
        "<p>Older links ending in #s12 can open a different paragraph after an "
        "archive update.</p>"
    ) in lines
    assert any(
        line.endswith(
            ", such as <!--email_off--><code>research-bot (+name@example.org)</code>"
            "<!--/email_off-->.</p>"
        )
        for line in lines
    )
    assert (
        f"<p>To report an accessibility issue, email {_POLICIES_EMAIL_LINK}.</p>"
    ) in lines
    assert (
        '<p>The site uses <a href="https://www.goatcounter.com/">GoatCounter</a> to '
        "collect anonymous statistics about visits and site usage. Search terms, "
        "copied text, and IP addresses are not stored by GoatCounter.</p>"
    ) in lines
    assert (
        "<p>Your browser stores the date of your last visit. If you return on a "
        "later day, GoatCounter counts a returning visit, but isn&#x27;t told when "
        "you last visited.</p>"
    ) in lines
    assert lines[-2] == "<p>Last revised 25 December 2026.</p>"


def test_the_policies_page_leaves_out_the_lines_that_need_a_setting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "contact_email", None)
    monkeypatch.setattr(settings, "goatcounter_site_url", None)
    client = _get_client(tmp_path, monkeypatch, preview_service.get_default_preview())

    lines = _get_root_contents(client.get("/about/policies").text).split("\n")

    assert [line for line in lines if line.startswith("<h2>")] == list(
        _POLICIES_SECTION_HEADINGS
    )
    assert "mailto:" not in "\n".join(lines)
    assert "GoatCounter" not in "\n".join(lines)
    assert "<p>Anyone can ask me to remove a report.</p>" in lines
    assert (
        '<p>To report an error, <a href="https://github.com/openhansard/hansard/issues/'
        'new?template=report-an-error.yml">open a public issue on GitHub</a>.</p>'
    ) in lines
    assert any(
        line.endswith("with VoiceOver, the Mac screen reader.</p>") for line in lines
    )
    assert lines[-3].startswith("<p>Open Hansard sets no cookies of its own.")
    assert lines[-2] == "<p>Last revised 25 December 2026.</p>"


def test_the_app_page_has_the_empty_root_the_server_fills() -> None:
    index_html = (_REPO_ROOT / "app" / "index.html").read_text()

    assert index_html.count(_EMPTY_ROOT) == 1


def _get_sitting_preview() -> PreviewData:
    return PreviewData(
        title="Sitting of 7 October 2026",
        description="2 reports.",
        preview_type=PreviewType.WEBSITE,
        path="/sittings/2026-10-07",
        is_found=True,
        report_title="",
        person_name="",
        ministry_feed_title="",
        sitting_date=None,
    )


def _get_sitting_report(
    report_slug: str, title: str, subtitle: str
) -> SittingReportData:
    return SittingReportData(
        report_slug=report_slug,
        title=title,
        subtitle=subtitle,
        report_type="bill",
        speech_number=1,
        is_text_available=True,
        division_count=0,
    )


def _get_all_minutes_response(
    sitting_date: date, file_urls: list[Optional[str]]
) -> GetAllMinutesResponse:
    return GetAllMinutesResponse(
        minutes=[
            MinutesData(
                sitting_date=sitting_date,
                status=MinutesStatus.TEXT_STORED,
                printed_label=None,
                printed_parliament=None,
                file_url=file_url,
                file_format=None,
            )
            for file_url in file_urls
        ],
        page=1,
        page_size=1,
        has_next_page=False,
        total_count=len(file_urls),
    )


@pytest.mark.parametrize(
    ("file_urls", "minutes_lines"),
    [
        (
            ["https://example.sg/votes?day=1&kind=minutes"],
            [
                '<p><a href="https://example.sg/votes?day=1&amp;kind=minutes">'
                "Minutes (Votes and Proceedings)</a></p>"
            ],
        ),
        ([None], []),
        ([], []),
    ],
)
def test_a_sitting_page_links_each_report_of_the_sitting(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    file_urls: list[Optional[str]],
    minutes_lines: list[str],
) -> None:
    def get_sitting(sitting_date: date, session: Session) -> GetSittingResponse:
        assert sitting_date == date(2026, 10, 7)
        return GetSittingResponse(
            sitting_date=sitting_date,
            parliament_number=15,
            volume_number=96,
            sitting_number=39,
            session_number=1,
            previous_sitting_date=None,
            next_sitting_date=None,
            reports=[
                _get_sitting_report("bill-1", "SUPPLY <BILL>", "Second Reading"),
                _get_sitting_report("00069110-ZZ_1#id004-budget", "BUDGET", ""),
            ],
            is_attendance_available=False,
            attendance=[],
        )

    def get_sitting_report_people(
        sitting_date: date, session: Session
    ) -> dict[str, SittingReportPeopleData]:
        return {
            "bill-1": SittingReportPeopleData(
                askers=[],
                first_speaker=SittingPersonData(
                    person_id=1, person_slug="grace-fu", person_name="Grace <Fu>"
                ),
            ),
            "00069110-ZZ_1#id004-budget": SittingReportPeopleData(
                askers=[], first_speaker=None
            ),
        }

    def get_all_minutes(
        page: int,
        page_size: int,
        status: Optional[MinutesStatus],
        date_from: Optional[date],
        date_to: Optional[date],
        session: Session,
    ) -> GetAllMinutesResponse:
        assert status is None
        assert date_from == date(2026, 10, 7)
        assert date_to == date(2026, 10, 7)
        return _get_all_minutes_response(date(2026, 10, 7), file_urls)

    monkeypatch.setattr(sitting_service, "get_sitting", get_sitting)
    monkeypatch.setattr(
        sitting_service, "get_sitting_report_people", get_sitting_report_people
    )
    monkeypatch.setattr(minutes_service, "get_all_minutes", get_all_minutes)
    client = _get_client(tmp_path, monkeypatch, _get_sitting_preview())

    root_contents = _get_root_contents(client.get("/sittings/2026-10-07").text)

    assert root_contents.split("\n") == [
        "<main data-page-text>",
        '<h1>Sitting of <time datetime="2026-10-07">7 October 2026</time></h1>',
        *minutes_lines,
        "<ul>",
        '<li><a href="/reports/bill-1">SUPPLY &lt;BILL&gt;</a><br>Second Reading<br>'
        'Bill. <a href="/people/1-grace-fu">Grace &lt;Fu&gt;</a> spoke first.</li>',
        '<li><a href="/reports/00069110-ZZ_1%23id004-budget">BUDGET</a><br>Bill.</li>',
        "</ul>",
        "</main>",
    ]


@pytest.mark.parametrize(
    ("error", "headers", "status_code"),
    [
        (SittingNotFoundException, _CRAWLER_HEADERS, status.HTTP_200_OK),
        (
            OperationalError("SELECT 1", {}, Exception("connection refused")),
            _BROWSER_HEADERS,
            status.HTTP_200_OK,
        ),
        (
            OperationalError("SELECT 1", {}, Exception("connection refused")),
            _CRAWLER_HEADERS,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        ),
    ],
)
def test_a_sitting_that_cannot_be_shown_leaves_the_root_empty(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    error: Exception,
    headers: dict[str, str],
    status_code: int,
) -> None:
    def raise_error(sitting_date: date, session: Session) -> GetSittingResponse:
        raise error

    monkeypatch.setattr(sitting_service, "get_sitting", raise_error)
    client = _get_client(tmp_path, monkeypatch, _get_sitting_preview())

    response = client.get("/sittings/2026-10-07", headers=headers)

    assert response.status_code == status_code
    assert _EMPTY_ROOT in response.text


def _get_sittings_preview() -> PreviewData:
    return PreviewData(
        title="Sittings",
        description="An archive.",
        preview_type=PreviewType.WEBSITE,
        path="/sittings",
        is_found=True,
        report_title="",
        person_name="",
        ministry_feed_title="",
        sitting_date=None,
    )


def test_the_sittings_page_of_a_parliament_links_each_sitting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def get_all_sittings(
        parliament_number: int,
        year: Optional[int],
        assembly_election_year: Optional[int],
        session: Session,
    ) -> GetAllSittingsResponse:
        assert parliament_number == 0
        return GetAllSittingsResponse(
            sittings=[_get_sitting(date(1955, 4, 22)), _get_sitting(date(1955, 4, 23))]
        )

    monkeypatch.setattr(sitting_service, "get_all_sittings", get_all_sittings)
    client = _get_client(tmp_path, monkeypatch, _get_sittings_preview())

    root_contents = _get_root_contents(client.get("/sittings?parliament=0").text)

    assert root_contents.split("\n") == [
        "<main data-page-text>",
        "<h1>Sittings</h1>",
        "<h2>Legislative Assembly</h2>",
        "<ul>",
        '<li><a href="/sittings/1955-04-22">22 April 1955</a></li>',
        '<li><a href="/sittings/1955-04-23">23 April 1955</a></li>',
        "</ul>",
        "</main>",
    ]


def test_the_sittings_page_of_an_assembly_term_is_headed_by_its_years(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def get_all_sittings(
        parliament_number: Optional[int],
        year: Optional[int],
        assembly_election_year: Optional[int],
        session: Session,
    ) -> GetAllSittingsResponse:
        assert (parliament_number, year, assembly_election_year) == (None, None, 1959)
        return GetAllSittingsResponse(sittings=[_get_sitting(date(1959, 7, 1))])

    monkeypatch.setattr(sitting_service, "get_all_sittings", get_all_sittings)
    monkeypatch.setattr(
        parliament_service,
        "get_all_parliaments",
        lambda session: _get_all_parliaments_response([_get_parliament(0)]),
    )
    client = _get_client(tmp_path, monkeypatch, _get_sittings_preview())

    root_contents = _get_root_contents(client.get("/sittings?assembly=1959").text)

    assert root_contents.split("\n") == [
        "<main data-page-text>",
        "<h1>Sittings</h1>",
        f"<h2>{_LEGISLATIVE_ASSEMBLY_1959_LABEL}</h2>",
        "<ul>",
        '<li><a href="/sittings/1959-07-01">1 July 1959</a></li>',
        "</ul>",
        "</main>",
    ]


@pytest.mark.parametrize("query", ["?assembly=nineteen", "?assembly=1800"])
def test_an_assembly_sittings_page_with_no_such_term_gets_no_text(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, query: str
) -> None:
    def raise_not_found(
        parliament_number: Optional[int],
        year: Optional[int],
        assembly_election_year: Optional[int],
        session: Session,
    ) -> GetAllSittingsResponse:
        raise LegislativeAssemblyNotFoundException

    monkeypatch.setattr(sitting_service, "get_all_sittings", raise_not_found)
    client = _get_client(tmp_path, monkeypatch, _get_sittings_preview())

    response = client.get(f"/sittings{query}")

    assert _EMPTY_ROOT in response.text


@pytest.mark.parametrize("query", ["", "?parliament=fifteen", "?parliament=99"])
def test_a_sittings_page_with_no_parliament_or_no_sittings_gets_no_text(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, query: str
) -> None:
    monkeypatch.setattr(
        sitting_service,
        "get_all_sittings",
        lambda parliament_number, year, assembly_election_year, session: (
            GetAllSittingsResponse(sittings=[])
        ),
    )
    client = _get_client(tmp_path, monkeypatch, _get_sittings_preview())

    response = client.get(f"/sittings{query}")

    assert _EMPTY_ROOT in response.text


@pytest.mark.parametrize(
    ("headers", "status_code"),
    [
        (_BROWSER_HEADERS, status.HTTP_200_OK),
        (_CRAWLER_HEADERS, status.HTTP_503_SERVICE_UNAVAILABLE),
    ],
)
def test_a_database_failure_leaves_the_sittings_root_empty(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    headers: dict[str, str],
    status_code: int,
) -> None:
    def raise_error(
        parliament_number: int,
        year: Optional[int],
        assembly_election_year: Optional[int],
        session: Session,
    ) -> GetAllSittingsResponse:
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    monkeypatch.setattr(sitting_service, "get_all_sittings", raise_error)
    client = _get_client(tmp_path, monkeypatch, _get_sittings_preview())

    response = client.get("/sittings?parliament=15", headers=headers)

    assert response.status_code == status_code
    assert _EMPTY_ROOT in response.text


def _get_person_preview() -> PreviewData:
    return PreviewData(
        title="Tan & Lee, speeches in Parliament",
        description="Tan & Lee's speeches.",
        preview_type=PreviewType.WEBSITE,
        path="/people/7-tan-lee",
        is_found=True,
        report_title="",
        person_name="Tan <b>& Lee",
        ministry_feed_title="",
        sitting_date=None,
    )


def _get_person_membership(
    parliament_number: int,
    party: str,
    is_member: bool,
    constituencies: list[str],
    legislative_assembly_election_year: Optional[int] = None,
) -> PersonMembershipData:
    return PersonMembershipData(
        parliament_number=parliament_number,
        legislative_assembly_election_year=legislative_assembly_election_year,
        party=party,
        party_affiliations=[],
        is_legislative_assembly=parliament_number == 0,
        is_member=is_member,
        is_sitting=False,
        constituencies=constituencies,
        first_sitting_date=None,
        last_sitting_date=None,
        present_count=0,
        absent_count=0,
        address_count=0,
    )


def _get_person(memberships: list[PersonMembershipData]) -> GetPersonResponse:
    return GetPersonResponse(
        person_id=7,
        person_slug="tan-lee",
        canonical_name="Tan <b>& Lee",
        name_variants=[],
        name_spellings=[],
        memberships=memberships,
        parliament_counts=[],
    )


def _get_person_report(
    report_slug: str, title: str, sitting_date: date
) -> PersonReportData:
    return PersonReportData(
        report_slug=report_slug,
        title=title,
        subtitle="",
        report_type="bill",
        sitting_date=sitting_date,
        parliament_number=14,
        speech_count=3,
        first_speech_ordinal=None,
        division_count=0,
    )


def _get_person_reports_response(
    reports: list[PersonReportData], has_next_page: bool
) -> GetPersonReportsResponse:
    return GetPersonReportsResponse(
        reports=reports,
        page=1,
        page_size=20,
        has_next_page=has_next_page,
        total_count=1_234,
        questions_asked_count=0,
        type_counts=[],
    )


def test_a_person_page_lists_memberships_and_every_report_by_parliament(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    person_report_arguments: list[tuple[object, ...]] = []

    def get_person_reports(*arguments: object) -> GetPersonReportsResponse:
        person_report_arguments.append(arguments[:-1])
        return _get_person_reports_response(
            [
                _get_person_report("bill-818", "SUPPLY BILL", date(2020, 1, 1)),
                _get_person_report(
                    "00069110-ZZ_1#id004-budget", "BUDGET <i>", date(2019, 3, 1)
                ),
            ],
            False,
        )

    monkeypatch.setattr(
        person_service,
        "get_person",
        lambda person_id, session: _get_person(
            [
                _get_person_membership(0, "Labour Front", True, ["Cairnhill"]),
                _get_person_membership(
                    14, "People's Action Party", True, ["Tampines", "Tampines East"]
                ),
                _get_person_membership(15, "", False, []),
            ]
        ),
    )
    monkeypatch.setattr(person_service, "get_person_reports", get_person_reports)
    monkeypatch.setattr(
        parliament_service,
        "get_all_parliaments",
        lambda session: _get_all_parliaments_response([]),
    )
    client = _get_client(tmp_path, monkeypatch, _get_person_preview())

    response = client.get("/people/7-tan")

    assert person_report_arguments == [(7, 1, 1_000_000, None, None)]
    assert response.status_code == status.HTTP_200_OK
    assert _get_root_contents(response.text).split("\n") == [
        "<main data-page-text>",
        "<h1>Tan &lt;b&gt;&amp; Lee</h1>",
        "<h2>Memberships</h2>",
        "<table>",
        "<tr><th>Parliament</th><th>Party</th><th>Constituencies</th></tr>",
        "<tr><td>Legislative Assembly</td><td>Labour Front</td><td>Cairnhill</td></tr>",
        "<tr><td>Parliament 14</td><td>People&#x27;s Action Party</td>"
        "<td>Tampines, Tampines East</td></tr>",
        "<tr><td>Parliament 15 (not a member)</td><td></td><td></td></tr>",
        "</table>",
        "<h2>Reports</h2>",
        '<p><a href="/search?person=7">Search this person&#x27;s speeches</a></p>',
        "<h3>Parliament 14</h3>",
        "<p>2 reports</p>",
        "<ol>",
        '<li><a href="/reports/bill-818">SUPPLY BILL</a>, 1 January 2020, Bill</li>',
        '<li><a href="/reports/00069110-ZZ_1%23id004-budget">BUDGET &lt;i&gt;</a>, '
        "1 March 2019, Bill</li>",
        "</ol>",
        "</main>",
    ]


def test_a_person_with_no_reports_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        person_service,
        "get_person",
        lambda person_id, session: _get_person(
            [_get_person_membership(14, "Workers' Party", True, ["Aljunied"])]
        ),
    )
    monkeypatch.setattr(
        person_service,
        "get_person_reports",
        lambda *arguments: _get_person_reports_response([], False),
    )
    monkeypatch.setattr(
        parliament_service,
        "get_all_parliaments",
        lambda session: _get_all_parliaments_response([]),
    )
    client = _get_client(tmp_path, monkeypatch, _get_person_preview())

    root_lines = _get_root_contents(client.get("/people/7-tan").text).split("\n")

    assert root_lines[-3:] == [
        "<h2>Reports</h2>",
        "<p>The archive has no paragraphs credited to Tan &lt;b&gt;&amp; Lee.</p>",
        "</main>",
    ]


def test_the_people_page_names_an_assembly_membership_by_its_term_years(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        person_service,
        "get_all_persons",
        lambda parliament_number, party, constituency, session: GetAllPersonsResponse(
            persons=[
                PersonData(
                    person_id=7,
                    person_slug="tan",
                    canonical_name="Tan",
                    name_variants=[],
                    name_spellings=[],
                    memberships=[
                        MembershipData(
                            parliament_number=0,
                            legislative_assembly_election_year=1963,
                            party="People's Action Party",
                            party_affiliations=[],
                            is_legislative_assembly=True,
                            is_member=True,
                            is_sitting=False,
                            constituencies=["Nee Soon"],
                            first_sitting_date=None,
                            last_sitting_date=None,
                        )
                    ],
                )
            ]
        ),
    )
    monkeypatch.setattr(
        parliament_service,
        "get_all_parliaments",
        lambda session: _get_all_parliaments_response([]),
    )
    client = _get_client(tmp_path, monkeypatch, preview_service.get_default_preview())

    root_contents = _get_root_contents(client.get("/people").text)

    assert (
        f'<li><a href="/people/7-tan">Tan</a><br>{_LEGISLATIVE_ASSEMBLY_1963_LABEL}, '
        "Nee Soon, People&#x27;s Action Party</li>"
    ) in root_contents.split("\n")


def test_a_person_page_names_an_assembly_membership_by_its_term_years(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        person_service,
        "get_person",
        lambda person_id, session: _get_person(
            [
                _get_person_membership(0, "Labour Front", True, ["Cairnhill"], 1955),
                _get_person_membership(
                    0, "People's Action Party", True, ["Nee Soon"], 1963
                ),
                _get_person_membership(0, "", False, [], 1959),
            ]
        ),
    )
    monkeypatch.setattr(
        person_service,
        "get_person_reports",
        lambda *arguments: _get_person_reports_response([], False),
    )
    monkeypatch.setattr(
        parliament_service,
        "get_all_parliaments",
        lambda session: _get_all_parliaments_response([]),
    )
    client = _get_client(tmp_path, monkeypatch, _get_person_preview())

    root_lines = _get_root_contents(client.get("/people/7-tan").text).split("\n")

    assert root_lines[5:8] == [
        f"<tr><td>{_LEGISLATIVE_ASSEMBLY_1955_LABEL}</td><td>Labour Front</td>"
        "<td>Cairnhill</td></tr>",
        f"<tr><td>{_LEGISLATIVE_ASSEMBLY_1963_LABEL}</td>"
        "<td>People&#x27;s Action Party</td><td>Nee Soon</td></tr>",
        f"<tr><td>{_LEGISLATIVE_ASSEMBLY_1959_LABEL} (not a member)</td>"
        "<td></td><td></td></tr>",
    ]


@pytest.mark.parametrize(
    ("error", "headers", "status_code"),
    [
        (PersonNotFoundException, _CRAWLER_HEADERS, status.HTTP_200_OK),
        (
            OperationalError("SELECT 1", {}, Exception("connection refused")),
            _BROWSER_HEADERS,
            status.HTTP_200_OK,
        ),
        (
            OperationalError("SELECT 1", {}, Exception("connection refused")),
            _CRAWLER_HEADERS,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        ),
    ],
)
def test_a_person_who_cannot_be_shown_leaves_the_root_empty(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    error: Exception,
    headers: dict[str, str],
    status_code: int,
) -> None:
    def raise_error(person_id: int, session: Session) -> GetPersonResponse:
        raise error

    monkeypatch.setattr(person_service, "get_person", raise_error)
    client = _get_client(tmp_path, monkeypatch, _get_person_preview())

    response = client.get("/people/7-tan", headers=headers)

    assert response.status_code == status_code
    assert _EMPTY_ROOT in response.text


def test_a_person_page_head_carries_the_name_and_canonical_url_as_a_person(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def raise_not_found(person_id: int, session: Session) -> GetPersonResponse:
        raise PersonNotFoundException

    monkeypatch.setattr(person_service, "get_person", raise_not_found)
    client = _get_site_client(
        tmp_path, monkeypatch, _get_person_preview(), "https://hansard.example.sg/"
    )

    structured_data_match = _STRUCTURED_DATA.search(client.get("/people/7-tan").text)

    assert structured_data_match is not None
    assert "<" not in structured_data_match.group(1)
    assert json.loads(structured_data_match.group(1)) == {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "Tan <b>& Lee",
        "url": "https://hansard.example.sg/people/7-tan-lee",
    }


_COVERAGE_LINE = (
    "<p>This is an unofficial, English-only archive of Singapore&#x27;s "
    "parliamentary debates since 1955.</p>"
)


def _get_search_preview() -> PreviewData:
    return PreviewData(
        title="Search",
        description="An archive.",
        preview_type=PreviewType.WEBSITE,
        path="/search",
        is_found=True,
        report_title="",
        person_name="",
        ministry_feed_title="",
        sitting_date=None,
    )


def _get_speech_match(
    report_slug: str, title: str, ordinal: int, speaker_label: str, snippet: str
) -> SpeechMatchData:
    return SpeechMatchData(
        report_slug=report_slug,
        title=title,
        subtitle="",
        report_type="bill",
        sitting_date=date(2020, 1, 1),
        parliament_number=14,
        ordinal=ordinal,
        speaker_label=speaker_label,
        kind=None,
        person_id=None,
        person_slug="",
        person_name="",
        snippet=snippet,
        anchor="",
        report_match_count=1,
        division_count=0,
        reading_label="",
        report_links=[],
    )


def _get_search_speeches_response(
    results: list[SpeechMatchData], has_next_page: bool
) -> SearchSpeechesResponse:
    return SearchSpeechesResponse(
        results=results,
        page=1,
        page_size=20,
        has_next_page=has_next_page,
        total_count=1_000,
        is_total_capped=True,
        added_forms=[],
    )


def _fail_if_search_runs(*arguments: object) -> SearchSpeechesResponse:
    raise AssertionError("the search should not run")


def test_a_search_page_lists_the_first_page_of_speech_matches(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    search_arguments: list[tuple[object, ...]] = []

    def search_speeches(*arguments: object) -> SearchSpeechesResponse:
        search_arguments.append(arguments[:-1])
        return _get_search_speeches_response(
            [
                _get_speech_match(
                    "bill-818",
                    "SUPPLY BILL",
                    3,
                    "Mr Tan",
                    "the <mark>default</mark> rate",
                ),
                _get_speech_match("bill-819", "LOANS BILL", 1, "", "no marks here"),
            ],
            True,
        )

    monkeypatch.setattr(search_service, "search_speeches", search_speeches)
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    response = client.get("/search?q=+default+interest+&type=bill&page=2&tab=speeches")

    assert search_arguments == [
        (
            "default interest",
            None,
            None,
            None,
            ReportType.BILL,
            None,
            None,
            None,
            None,
            None,
            None,
            SearchSort.DATE,
            2,
            20,
            None,
        )
    ]
    assert response.status_code == status.HTTP_200_OK
    assert response.headers["vary"] == "Sec-Fetch-Dest, User-Agent"
    assert _get_root_contents(response.text).split("\n") == [
        "<main data-page-text>",
        "<h1>Search</h1>",
        _COVERAGE_LINE,
        "<p>more than 1,000 paragraph matches</p>",
        '<p><a href="/search?q=+default+interest+&amp;type=bill&amp;tab=reports">'
        "Report matches</a></p>",
        "<ol>",
        '<li><a href="/reports/bill-818?hl=default+interest#s3">SUPPLY BILL</a>, '
        '<time datetime="2020-01-01">1 January 2020</time><br>'
        "<strong>Mr Tan</strong>: the <mark>default</mark> rate</li>",
        '<li><a href="/reports/bill-819?hl=default+interest#s1">LOANS BILL</a>, '
        '<time datetime="2020-01-01">1 January 2020</time><br>no marks here</li>',
        "</ol>",
        '<p><a href="/search?q=+default+interest+&amp;type=bill&amp;page=3">'
        "Next page</a></p>",
        "</main>",
    ]


def test_search_text_is_escaped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        search_service,
        "search_speeches",
        lambda *arguments: _get_search_speeches_response(
            [
                _get_speech_match(
                    "00069110-ZZ_1#id004-budget",
                    "<script>alert(1)</script>",
                    2,
                    'Mr "A" & B',
                    "1 < 2 <mark>tax</mark> </li><script>alert(2)</script>",
                )
            ],
            False,
        ),
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_contents = _get_root_contents(
        client.get("/search", params={"q": 'tax "x" <b>'}).text
    )

    assert "<script" not in root_contents
    assert "<b>" not in root_contents
    assert (
        '<a href="/reports/00069110-ZZ_1%23id004-budget?hl=tax+%22x%22+%3Cb%3E#s2">'
        "&lt;script&gt;alert(1)&lt;/script&gt;</a>"
    ) in root_contents
    assert (
        "<strong>Mr &quot;A&quot; &amp; B</strong>: 1 &lt; 2 <mark>tax</mark> "
        "&lt;/li&gt;&lt;script&gt;alert(2)&lt;/script&gt;</li>"
    ) in root_contents


@pytest.mark.parametrize(
    ("query", "report_link"),
    [
        ("?q=%22carbon+tax%22", "/reports/bill-818?hl=%22%5C%22carbon+tax%5C%22%22#s3"),
        ("?q=2024", "/reports/bill-818?hl=%222024%22#s3"),
        ("?person=7", "/reports/bill-818#s3"),
    ],
)
def test_a_search_match_links_its_paragraph_as_the_app_does(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, query: str, report_link: str
) -> None:
    monkeypatch.setattr(
        search_service,
        "search_speeches",
        lambda *arguments: _get_search_speeches_response(
            [_get_speech_match("bill-818", "SUPPLY BILL", 3, "", "text")], False
        ),
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_contents = _get_root_contents(client.get(f"/search{query}").text)

    assert f'<a href="{report_link}">SUPPLY BILL</a>' in root_contents


@pytest.mark.parametrize(
    "headers",
    [
        {"sec-fetch-dest": "document"},
        *[
            {**_BROWSER_HEADERS, "User-Agent": user_agent}
            for user_agent in _BROWSER_USER_AGENTS
        ],
    ],
)
def test_a_browser_page_load_runs_no_search_and_gets_the_same_page_otherwise(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, headers: dict[str, str]
) -> None:
    monkeypatch.setattr(
        search_service,
        "search_speeches",
        lambda *arguments: _get_search_speeches_response(
            [_get_speech_match("bill-818", "SUPPLY BILL", 3, "", "text")], False
        ),
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())
    fetcher_response = client.get("/search?q=default")
    monkeypatch.setattr(search_service, "search_speeches", _fail_if_search_runs)

    browser_response = client.get("/search?q=default", headers=headers)

    assert _get_root_contents(fetcher_response.text) != ""
    assert _EMPTY_ROOT in browser_response.text
    assert _ROOT_CONTENTS.sub("", browser_response.text) == _ROOT_CONTENTS.sub(
        "", fetcher_response.text
    )
    assert browser_response.status_code == fetcher_response.status_code
    assert browser_response.headers["vary"] == "Sec-Fetch-Dest, User-Agent"
    assert browser_response.headers["cache-control"] == "no-cache"


@pytest.mark.parametrize(
    ("error", "note"),
    [
        (
            SearchBusyException,
            "Search is busy. Too many searches are running. Try again in a moment.",
        ),
        (
            SearchTimedOutException,
            "The search took too long. Choose a Type, or set From and To "
            "dates to search a shorter period.",
        ),
        (
            SearchConstituencyNotFoundException,
            "No constituency called Tampines &amp; &lt;i&gt;Changkat&lt;/i&gt;. "
            "Check the spelling. A "
            "constituency can be listed under another name after its boundaries "
            "change.",
        ),
    ],
)
def test_a_search_that_fails_writes_the_line_the_app_shows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: Exception, note: str
) -> None:
    def raise_error(*arguments: object) -> SearchSpeechesResponse:
        raise error

    monkeypatch.setattr(search_service, "search_speeches", raise_error)
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    response = client.get(
        "/search",
        params={"q": "default", "constituency": " Tampines & <i>Changkat</i> "},
    )

    assert response.status_code == status.HTTP_200_OK
    assert _get_root_contents(response.text).split("\n") == [
        "<main data-page-text>",
        "<h1>Search</h1>",
        _COVERAGE_LINE,
        f"<p>{note}</p>",
        "</main>",
    ]


@pytest.mark.parametrize(
    ("query", "note"),
    [
        (
            "?q=-covid",
            "Add a word to search for. A minus sign, NOT, or % leaves out a word. "
            "On Paragraph matches, you can choose a person or constituency "
            "filter instead of adding a word.",
        ),
        ("?q=default&page=51", "Couldn&#x27;t run the search."),
        ("?q=default&type=no-such-type", "Couldn&#x27;t run the search."),
        ("?q=default&from=1899-12-31", "Couldn&#x27;t run the search."),
        (f"?q={'a' * 257}", "Couldn&#x27;t run the search."),
    ],
)
def test_a_search_the_api_would_refuse_writes_a_line_and_runs_no_search(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, query: str, note: str
) -> None:
    monkeypatch.setattr(search_service, "search_speeches", _fail_if_search_runs)
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_contents = _get_root_contents(client.get(f"/search{query}").text)

    assert root_contents.split("\n") == [
        "<main data-page-text>",
        "<h1>Search</h1>",
        _COVERAGE_LINE,
        f"<p>{note}</p>",
        "</main>",
    ]


@pytest.mark.parametrize(
    ("query", "lines"),
    [
        (
            "?q=zebrafinch",
            [
                '<p><a href="/search?q=zebrafinch&amp;tab=reports">Report matches</a></p>',
                "<p>No paragraph matches. Every word must appear in the same "
                "paragraph. Try using fewer words. Common words like &quot;the&quot; "
                "are ignored.</p>",
            ],
        ),
        (
            "?person=7",
            ["<p>No paragraphs. Try a wider date range or another Parliament.</p>"],
        ),
    ],
)
def test_a_search_with_no_matches_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, query: str, lines: list[str]
) -> None:
    monkeypatch.setattr(
        search_service,
        "search_speeches",
        lambda *arguments: _get_search_speeches_response([], False),
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_contents = _get_root_contents(client.get(f"/search{query}").text)

    assert root_contents.split("\n") == [
        "<main data-page-text>",
        "<h1>Search</h1>",
        _COVERAGE_LINE,
        *lines,
        "</main>",
    ]


@pytest.mark.parametrize(
    ("headers", "status_code"),
    [
        (_BROWSER_HEADERS, status.HTTP_200_OK),
        (_CRAWLER_HEADERS, status.HTTP_503_SERVICE_UNAVAILABLE),
    ],
)
def test_a_database_failure_leaves_the_search_root_empty(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    headers: dict[str, str],
    status_code: int,
) -> None:
    def raise_error(*arguments: object) -> SearchSpeechesResponse:
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    monkeypatch.setattr(search_service, "search_speeches", raise_error)
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    response = client.get("/search?q=default", headers=headers)

    assert response.status_code == status_code
    assert _EMPTY_ROOT in response.text


def _get_report_match(report_slug: str, title: str) -> ReportMatchData:
    return ReportMatchData(
        report_slug=report_slug,
        title=title,
        subtitle="",
        report_type="bill",
        sitting_date=date(2020, 1, 1),
        parliament_number=14,
        is_text_available=True,
        snippet="",
        division_count=0,
        report_links=[],
    )


def _get_search_reports_response(
    results: list[ReportMatchData], has_next_page: bool
) -> SearchReportsResponse:
    return SearchReportsResponse(
        results=results,
        page=1,
        page_size=20,
        has_next_page=has_next_page,
        total_count=1_000,
        is_total_capped=True,
        added_forms=[],
    )


def _get_report_words_match(
    report_slug: str, title: str, speech_ordinal: Optional[int]
) -> ReportWordsMatchData:
    return ReportWordsMatchData(
        report_slug=report_slug,
        title=title,
        subtitle="",
        report_type="bill",
        sitting_date=date(2020, 1, 1),
        parliament_number=14,
        is_text_available=True,
        snippet="",
        division_count=0,
        reading_label="",
        speech_ordinal=speech_ordinal,
        speaker_label="" if speech_ordinal is None else "Mr Tan",
        speech_snippet=""
        if speech_ordinal is None
        else "a <mark>default</mark> of 1 & 2",
        report_links=[],
    )


def _get_search_report_matches_response(
    results: list[ReportWordsMatchData], has_next_page: bool
) -> SearchReportMatchesResponse:
    return SearchReportMatchesResponse(
        results=results,
        page=1,
        page_size=20,
        has_next_page=has_next_page,
        total_count=1_000,
        is_total_capped=True,
        added_forms=[],
    )


def _fail_if_report_list_runs(*arguments: object) -> SearchReportsResponse:
    raise AssertionError("the report list should not run")


def _fail_if_report_matches_search_runs(
    *arguments: object,
) -> SearchReportMatchesResponse:
    raise AssertionError("the report matches search should not run")


@pytest.mark.parametrize("tab", ["reports", "titles"])
def test_a_report_matches_search_lists_the_first_page_of_report_matches(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, tab: str
) -> None:
    search_arguments: list[tuple[object, ...]] = []

    def search_report_matches(*arguments: object) -> SearchReportMatchesResponse:
        search_arguments.append(arguments[:-1])
        return _get_search_report_matches_response(
            [
                _get_report_words_match("bill-818", "SUPPLY BILL", 3),
                _get_report_words_match(
                    "00069110-ZZ_1#id004-budget", "<script>alert(1)</script>", None
                ),
            ],
            True,
        )

    monkeypatch.setattr(search_service, "search_report_matches", search_report_matches)
    monkeypatch.setattr(search_service, "search_reports", _fail_if_report_list_runs)
    monkeypatch.setattr(search_service, "search_speeches", _fail_if_search_runs)
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    response = client.get(f"/search?q=+default+interest+&type=bill&page=2&tab={tab}")

    assert search_arguments == [
        (
            "default interest",
            None,
            None,
            None,
            ReportType.BILL,
            None,
            None,
            None,
            None,
            SearchSort.RELEVANCE,
            2,
            20,
        )
    ]
    assert response.status_code == status.HTTP_200_OK
    assert response.headers["vary"] == "Sec-Fetch-Dest, User-Agent"
    assert _get_root_contents(response.text).split("\n") == [
        "<main data-page-text>",
        "<h1>Search</h1>",
        _COVERAGE_LINE,
        "<p>more than 1,000 report matches</p>",
        '<p><a href="/search?q=+default+interest+&amp;type=bill">Paragraph matches</a></p>',
        "<ol>",
        '<li><a href="/reports/bill-818?hl=default+interest#s3">SUPPLY BILL</a>, '
        '<time datetime="2020-01-01">1 January 2020</time>'
        "<br><strong>Mr Tan</strong>: a <mark>default</mark> of 1 &amp; 2</li>",
        '<li><a href="/reports/00069110-ZZ_1%23id004-budget?hl=default+interest">'
        "&lt;script&gt;alert(1)&lt;/script&gt;</a>, "
        '<time datetime="2020-01-01">1 January 2020</time></li>',
        "</ol>",
        '<p><a href="/search?q=+default+interest+&amp;type=bill&amp;tab=reports'
        '&amp;page=3">Next page</a></p>',
        "</main>",
    ]


@pytest.mark.parametrize(
    ("query", "person_id", "act_sso_code", "sort"),
    [
        ("?q=tax&person=7&tab=reports", 7, None, SearchSort.RELEVANCE),
        ("?q=tax&act=MDA1973&tab=reports", None, "MDA1973", SearchSort.RELEVANCE),
        ("?q=tax&sort=date&tab=reports", None, None, SearchSort.DATE),
        ("?type=bill&tab=reports", None, None, SearchSort.DATE),
    ],
)
def test_a_report_matches_search_sends_the_person_the_act_and_the_sort_the_app_sends(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    query: str,
    person_id: Optional[int],
    act_sso_code: Optional[str],
    sort: SearchSort,
) -> None:
    search_arguments: list[tuple[object, ...]] = []

    def search_report_matches(*arguments: object) -> SearchReportMatchesResponse:
        search_arguments.append(arguments[:-1])
        return _get_search_report_matches_response([], False)

    monkeypatch.setattr(search_service, "search_report_matches", search_report_matches)
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    client.get(f"/search{query}")

    assert len(search_arguments) == 1
    assert search_arguments[0][5:] == (
        person_id,
        act_sso_code,
        None,
        None,
        sort,
        1,
        20,
    )


def test_an_old_titles_address_with_no_words_keeps_listing_reports(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    search_arguments: list[tuple[object, ...]] = []

    def search_reports(*arguments: object) -> SearchReportsResponse:
        search_arguments.append(arguments[:-1])
        return _get_search_reports_response(
            [_get_report_match("bill-818", "SUPPLY BILL")], True
        )

    monkeypatch.setattr(search_service, "search_reports", search_reports)
    monkeypatch.setattr(
        search_service, "search_report_matches", _fail_if_report_matches_search_runs
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_lines = _get_root_contents(
        client.get("/search?type=bill&tab=titles").text
    ).split("\n")

    assert search_arguments == [
        (
            "",
            None,
            None,
            None,
            ReportType.BILL,
            None,
            None,
            SearchSort.DATE,
            1,
            20,
        )
    ]
    assert root_lines[3:5] == [
        "<p>more than 1,000 reports</p>",
        '<p><a href="/search?type=bill">Paragraphs</a></p>',
    ]
    assert root_lines[-2] == (
        '<p><a href="/search?type=bill&amp;tab=titles&amp;page=2">Next page</a></p>'
    )


@pytest.mark.parametrize(
    "query",
    [
        "?q=tax&constituency=Tampines&tab=titles",
        "?person=7&tab=titles",
        "?q=-covid&person=7&tab=titles",
    ],
)
def test_a_titles_address_the_app_does_not_offer_lists_speech_matches(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, query: str
) -> None:
    monkeypatch.setattr(search_service, "search_reports", _fail_if_report_list_runs)
    monkeypatch.setattr(
        search_service, "search_report_matches", _fail_if_report_matches_search_runs
    )
    monkeypatch.setattr(
        search_service,
        "search_speeches",
        lambda *arguments: _get_search_speeches_response(
            [_get_speech_match("bill-818", "SUPPLY BILL", 3, "", "text")], False
        ),
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_contents = _get_root_contents(client.get(f"/search{query}").text)

    assert '#s3">SUPPLY BILL</a>' in root_contents
    assert "tab=titles" not in root_contents
    assert "tab=reports" not in root_contents


@pytest.mark.parametrize(
    ("query", "lines"),
    [
        (
            "?q=zebrafinch&tab=reports",
            [
                '<p><a href="/search?q=zebrafinch">Paragraph matches</a></p>',
                "<p>No report matches. Try using fewer words. Common words like "
                "&quot;the&quot; are ignored.</p>",
            ],
        ),
        (
            "?type=bill&tab=reports",
            [
                '<p><a href="/search?type=bill">Paragraphs</a></p>',
                "<p>No reports. Try a wider date range or another Parliament.</p>",
            ],
        ),
    ],
)
def test_a_report_matches_search_with_no_matches_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, query: str, lines: list[str]
) -> None:
    monkeypatch.setattr(
        search_service,
        "search_report_matches",
        lambda *arguments: _get_search_report_matches_response([], False),
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_contents = _get_root_contents(client.get(f"/search{query}").text)

    assert root_contents.split("\n") == [
        "<main data-page-text>",
        "<h1>Search</h1>",
        _COVERAGE_LINE,
        *lines,
        "</main>",
    ]


def test_a_report_list_with_no_reports_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        search_service,
        "search_reports",
        lambda *arguments: _get_search_reports_response([], False),
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_contents = _get_root_contents(client.get("/search?type=bill&tab=titles").text)

    assert root_contents.split("\n") == [
        "<main data-page-text>",
        "<h1>Search</h1>",
        _COVERAGE_LINE,
        '<p><a href="/search?type=bill">Paragraphs</a></p>',
        "<p>No reports. Try a wider date range or another Parliament.</p>",
        "</main>",
    ]


@pytest.mark.parametrize(
    ("error", "note"),
    [
        (
            SearchBusyException,
            "Search is busy. Too many searches are running. Try again in a moment.",
        ),
        (
            SearchTimedOutException,
            "The search took too long. Choose a Type, or set From and To "
            "dates to search a shorter period.",
        ),
    ],
)
def test_a_report_matches_search_that_fails_writes_the_line_the_app_shows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: Exception, note: str
) -> None:
    def raise_error(*arguments: object) -> SearchReportMatchesResponse:
        raise error

    monkeypatch.setattr(search_service, "search_report_matches", raise_error)
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_contents = _get_root_contents(client.get("/search?q=tax&tab=reports").text)

    assert root_contents.split("\n") == [
        "<main data-page-text>",
        "<h1>Search</h1>",
        _COVERAGE_LINE,
        f"<p>{note}</p>",
        "</main>",
    ]


@pytest.mark.parametrize(
    ("query", "root_contents"),
    [
        (
            "?q=-covid&tab=reports",
            "\n".join(
                [
                    "<main data-page-text>",
                    "<h1>Search</h1>",
                    _COVERAGE_LINE,
                    "<p>Add a word to search for. A minus sign, NOT, or % leaves out "
                    "a word. On Paragraph matches, you can choose a person or "
                    "constituency filter instead of adding a word.</p>",
                    "</main>",
                ]
            ),
        ),
        ("?tab=reports", ""),
        ("?tab=titles", ""),
    ],
)
def test_a_report_search_the_api_would_refuse_runs_no_search(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, query: str, root_contents: str
) -> None:
    monkeypatch.setattr(search_service, "search_reports", _fail_if_report_list_runs)
    monkeypatch.setattr(
        search_service, "search_report_matches", _fail_if_report_matches_search_runs
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    assert _get_root_contents(client.get(f"/search{query}").text) == root_contents


@pytest.mark.parametrize(
    ("headers", "status_code"),
    [
        (_BROWSER_HEADERS, status.HTTP_200_OK),
        (_CRAWLER_HEADERS, status.HTTP_503_SERVICE_UNAVAILABLE),
    ],
)
def test_a_database_failure_leaves_the_report_matches_root_empty(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    headers: dict[str, str],
    status_code: int,
) -> None:
    def raise_error(*arguments: object) -> SearchReportMatchesResponse:
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    monkeypatch.setattr(search_service, "search_report_matches", raise_error)
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    response = client.get("/search?q=tax&tab=reports", headers=headers)

    assert response.status_code == status_code
    assert _EMPTY_ROOT in response.text


@pytest.mark.parametrize(
    ("query", "total_count", "is_total_capped", "count_line"),
    [
        ("?q=tax&tab=reports", 1, False, "<p>1 report match</p>"),
        ("?q=tax&tab=reports", 2, False, "<p>2 report matches</p>"),
        ("?type=bill&tab=reports", 1, False, "<p>1 report</p>"),
        ("?type=bill&tab=reports", 1_000, True, "<p>more than 1,000 reports</p>"),
    ],
)
def test_a_report_matches_search_counts_report_matches_or_reports(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    query: str,
    total_count: int,
    is_total_capped: bool,
    count_line: str,
) -> None:
    monkeypatch.setattr(
        search_service,
        "search_report_matches",
        lambda *arguments: SearchReportMatchesResponse(
            results=[_get_report_words_match("bill-818", "SUPPLY BILL", None)],
            page=1,
            page_size=20,
            has_next_page=False,
            total_count=total_count,
            is_total_capped=is_total_capped,
            added_forms=[],
        ),
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_lines = _get_root_contents(client.get(f"/search{query}").text).split("\n")

    assert root_lines[3] == count_line


def test_a_speech_match_prints_the_cited_report_and_correction_lines_between_its_date_and_snippet(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    speech_match = _get_speech_match(
        "bill-818", "SUPPLY BILL", 3, "Mr Tan", "text"
    ).model_copy(
        update={
            "report_links": [
                _get_report_link_line(
                    ReportLinkRelation.REFERS_TO, "oral-answer-4224", "Reply"
                ),
                _get_report_link_line(
                    ReportLinkRelation.REFERS_TO_CORRECTED_BY,
                    "statement-3051",
                    "Reply <fix>",
                ),
                _get_report_link_line(
                    ReportLinkRelation.CORRECTED_BY, "clarification-9", "Fix"
                ),
                _get_report_link_line(
                    ReportLinkRelation.CORRECTS, "bill-1", "An older bill"
                ),
            ]
        }
    )
    monkeypatch.setattr(
        search_service,
        "search_speeches",
        lambda *arguments: _get_search_speeches_response([speech_match], False),
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_contents = _get_root_contents(client.get("/search?q=tax").text)

    assert (
        '<time datetime="2020-01-01">1 January 2020</time>'
        '<br>Answered in: <a href="/reports/oral-answer-4224">Reply</a>'
        "<br>That report corrected by: "
        '<a href="/reports/statement-3051">Reply &lt;fix&gt;</a>'
        '<br>Corrected by: <a href="/reports/clarification-9">Fix</a>'
        '<br>Corrects: <a href="/reports/bill-1">An older bill</a>'
        "<br><strong>Mr Tan</strong>: text</li>"
    ) in root_contents


def test_a_report_search_result_prints_its_correction_lines_under_its_date(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    correction_line = _get_report_link_line(
        ReportLinkRelation.CORRECTED_BY, "clarification-9", "Fix"
    )
    monkeypatch.setattr(
        search_service,
        "search_report_matches",
        lambda *arguments: _get_search_report_matches_response(
            [
                _get_report_words_match("bill-818", "SUPPLY BILL", 3).model_copy(
                    update={"report_links": [correction_line]}
                )
            ],
            False,
        ),
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_contents = _get_root_contents(client.get("/search?q=tax&tab=reports").text)

    assert (
        '<time datetime="2020-01-01">1 January 2020</time>'
        '<br>Corrected by: <a href="/reports/clarification-9">Fix</a>'
        "<br><strong>Mr Tan</strong>: a <mark>default</mark> of 1 &amp; 2</li>"
    ) in root_contents


def test_a_report_list_result_prints_its_correction_lines_under_its_date(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    correction_line = _get_report_link_line(
        ReportLinkRelation.CORRECTS, "bill-1", "An older bill"
    )
    monkeypatch.setattr(
        search_service,
        "search_reports",
        lambda *arguments: _get_search_reports_response(
            [
                _get_report_match("bill-818", "SUPPLY BILL").model_copy(
                    update={"report_links": [correction_line]}
                )
            ],
            False,
        ),
    )
    client = _get_client(tmp_path, monkeypatch, _get_search_preview())

    root_contents = _get_root_contents(client.get("/search?type=bill&tab=titles").text)

    assert (
        '<time datetime="2020-01-01">1 January 2020</time>'
        '<br>Corrects: <a href="/reports/bill-1">An older bill</a></li>'
    ) in root_contents


_BUDGET_YEAR_LINES = (
    "<ul>",
    '<li><a href="/budgets/2001">Budget 2001</a></li>',
    '<li><a href="/budgets/2000">Budget 2000</a></li>',
    "</ul>",
)


def _get_budget_preview() -> PreviewData:
    return PreviewData(
        title="Budget 2000",
        description="A Budget.",
        preview_type=PreviewType.WEBSITE,
        path="/budgets/2000",
        is_found=True,
        report_title="",
        person_name="",
        ministry_feed_title="",
        sitting_date=None,
    )


def _get_budget_root_lines(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, budget: GetBudgetResponse
) -> list[str]:
    def get_budget(financial_year: int, session: Session) -> GetBudgetResponse:
        assert financial_year == 2000
        return budget

    def get_all_budgets(session: Session) -> GetAllBudgetsResponse:
        return GetAllBudgetsResponse(financial_years=[2001, 2000])

    monkeypatch.setattr(budget_service, "get_budget", get_budget)
    monkeypatch.setattr(budget_service, "get_all_budgets", get_all_budgets)
    client = _get_client(tmp_path, monkeypatch, _get_budget_preview())

    return _get_root_contents(client.get("/budgets/2000").text).split("\n")


def test_a_budget_page_carries_every_row_and_link(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    budget = GetBudgetResponse(
        financial_year=2000,
        period_printed="1 April 2000 to 31 March 2001",
        first_sitting_date=date(1999, 12, 18),
        previous_financial_year=1999,
        next_financial_year=None,
        statements=[
            BudgetStatementData(
                title="BUDGET <STATEMENT>",
                reports=[
                    BudgetDebateData(
                        report_slug="budget-1", sitting_date=date(2000, 2, 25)
                    )
                ],
            ),
            BudgetStatementData(
                title="DEBATE <ON> STATEMENT",
                reports=[
                    BudgetDebateData(
                        report_slug=report_slug, sitting_date=date(2000, 2, 28)
                    )
                    for report_slug in ("budget-8", "budget-9")
                ],
            ),
        ],
        vote_on_account=BudgetVoteOnAccountData(
            reports=[
                BudgetDebateData(
                    report_slug=report_slug,
                    sitting_date=date(1999, 12, sitting_day),
                )
                for report_slug, sitting_day in (("budget-2", 18), ("budget-10", 19))
            ]
        ),
        head_sections=[
            BudgetHeadSectionData(
                side=None,
                heads=[
                    BudgetHeadData(
                        body_printed="LAW",
                        head_code="R",
                        head_printed="R",
                        debates=[
                            BudgetDebateData(
                                report_slug=report_slug,
                                sitting_date=date(2000, 3, sitting_day),
                            )
                            for report_slug, sitting_day in (
                                ("budget-3", 1),
                                ("budget-4", 1),
                                ("budget-5", 2),
                            )
                        ],
                    ),
                    BudgetHeadData(
                        body_printed="AUDIT",
                        head_code=None,
                        head_printed=None,
                        debates=[
                            BudgetDebateData(
                                report_slug="budget-6", sitting_date=date(2000, 3, 3)
                            )
                        ],
                    ),
                ],
                unnamed=[
                    BudgetUnnamedHeadsData(
                        report_slug="budget-7",
                        heads_printed=["B", "C"],
                        sitting_date=date(2000, 3, 4),
                    )
                ],
            )
        ],
        totals=[
            BudgetTotalData(
                side=BudgetSide.MAIN,
                amount_printed="$1,000",
                paper_printed="Cmd 1 of 2000",
                report_slug="budget-7",
                wording_printed="on account",
            )
        ],
        supply_bill=[
            BudgetSupplyBillData(
                report_slug="bill-1",
                title="SUPPLY BILL",
                stages=[BillStage.FIRST_READING],
                sitting_date=date(2000, 2, 26),
            ),
            BudgetSupplyBillData(
                report_slug="bill-2",
                title="SUPPLY BILL",
                stages=[BillStage.SECOND_READING_AGREED, BillStage.THIRD_READING],
                sitting_date=date(2000, 3, 5),
            ),
            BudgetSupplyBillData(
                report_slug="bill-3",
                title="CONSIDERATION OF MORE THAN ONE ITEM OF SUPPLY BILL",
                stages=[],
                sitting_date=date(2000, 3, 6),
            ),
        ],
        statement_in_bill_reading=None,
    )

    assert _get_budget_root_lines(tmp_path, monkeypatch, budget) == [
        "<main data-page-text>",
        "<h1>Budget 2000</h1>",
        "<p>Financial year 1 April 2000 to 31 March 2001</p>",
        "<p>Estimates in Paper Cmd 1 of 2000</p>",
        "<h2>Budget Statement</h2>",
        "<ul>",
        '<li>BUDGET &lt;STATEMENT&gt;<br><a href="/reports/budget-1">25 February 2000</a></li>',
        '<li>DEBATE &lt;ON&gt; STATEMENT<br><a href="/reports/budget-8">28 February 2000</a></li>',
        "</ul>",
        "<h2>Committee of Supply</h2>",
        "<ul>",
        '<li>Vote on account<br><a href="/reports/budget-2">18 December 1999</a> and <a href="/reports/budget-10">19 December 1999</a></li>',
        '<li><a href="/reports/budget-3">LAW</a><br>Head R, <a href="/reports/budget-3">1 March 2000</a> and <a href="/reports/budget-5">2 March 2000</a></li>',
        '<li><a href="/reports/budget-6">AUDIT</a><br><a href="/reports/budget-6">3 March 2000</a></li>',
        '<li>Heads B and C<br>Voted without debate, <a href="/reports/budget-7">4 March 2000</a></li>',
        "</ul>",
        "<h2>Totals voted</h2>",
        "<ul>",
        "<li>Main Estimates, $1,000 on account</li>",
        "</ul>",
        "<h2>Supply Bill</h2>",
        "<ul>",
        '<li>First reading<br><a href="/reports/bill-1">26 February 2000</a></li>',
        '<li>Second reading, Third reading<br><a href="/reports/bill-2">5 March 2000</a></li>',
        '<li>CONSIDERATION OF MORE THAN ONE ITEM OF SUPPLY BILL<br><a href="/reports/bill-3">6 March 2000</a></li>',
        "</ul>",
        *_BUDGET_YEAR_LINES,
        "</main>",
    ]


def test_a_budget_row_links_one_report_a_sitting_day(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def get_two_reports_of_one_day(row_name: str) -> list[BudgetDebateData]:
        return [
            BudgetDebateData(report_slug=report_slug, sitting_date=date(2000, 3, 1))
            for report_slug in (f"{row_name}-first", f"{row_name}-second")
        ]

    budget = GetBudgetResponse(
        financial_year=2000,
        period_printed=None,
        first_sitting_date=date(2000, 3, 1),
        previous_financial_year=None,
        next_financial_year=None,
        statements=[
            BudgetStatementData(
                title="STATEMENT", reports=get_two_reports_of_one_day("statement")
            )
        ],
        vote_on_account=BudgetVoteOnAccountData(
            reports=get_two_reports_of_one_day("account")
        ),
        head_sections=[
            BudgetHeadSectionData(
                side=None,
                heads=[
                    BudgetHeadData(
                        body_printed="LAW",
                        head_code=None,
                        head_printed=None,
                        debates=get_two_reports_of_one_day("head"),
                    )
                ],
                unnamed=[],
            )
        ],
        totals=[],
        supply_bill=[],
        statement_in_bill_reading=None,
    )

    assert [
        line
        for line in _get_budget_root_lines(tmp_path, monkeypatch, budget)
        if line.startswith("<li>")
    ] == [
        '<li>STATEMENT<br><a href="/reports/statement-first">1 March 2000</a></li>',
        '<li>Vote on account<br><a href="/reports/account-first">1 March 2000</a></li>',
        '<li><a href="/reports/head-first">LAW</a><br><a href="/reports/head-first">1 March 2000</a></li>',
        *_BUDGET_YEAR_LINES[1:-1],
    ]


@pytest.mark.parametrize(
    ("financial_year", "heading"),
    [(1963, "Appropriation Bill"), (1964, "Supply Bill")],
)
def test_a_budget_page_heads_the_bill_by_its_year(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    financial_year: int,
    heading: str,
) -> None:
    budget = GetBudgetResponse(
        financial_year=financial_year,
        period_printed=None,
        first_sitting_date=date(1963, 6, 7),
        previous_financial_year=None,
        next_financial_year=None,
        statements=[],
        vote_on_account=None,
        head_sections=[],
        totals=[],
        supply_bill=[
            BudgetSupplyBillData(
                report_slug="bill-1",
                title="BILL",
                stages=[BillStage.FIRST_READING],
                sitting_date=date(1963, 6, 7),
            )
        ],
        statement_in_bill_reading=None,
    )

    assert f"<h2>{heading}</h2>" in _get_budget_root_lines(
        tmp_path, monkeypatch, budget
    )


def test_a_budget_page_lists_two_sides_apart_and_links_the_speech_in_the_bill(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    budget = GetBudgetResponse(
        financial_year=2000,
        period_printed=None,
        first_sitting_date=date(1999, 11, 9),
        previous_financial_year=None,
        next_financial_year=None,
        statements=[],
        vote_on_account=None,
        head_sections=[
            BudgetHeadSectionData(
                side=side,
                heads=[
                    BudgetHeadData(
                        body_printed=None,
                        head_code=head_printed,
                        head_printed=head_printed,
                        debates=[
                            BudgetDebateData(
                                report_slug="budget-1", sitting_date=date(2000, 3, 1)
                            )
                        ],
                    )
                ],
                unnamed=[],
            )
            for side, head_printed in (
                (BudgetSide.MAIN, "0601"),
                (BudgetSide.DEVELOPMENT, "D 20"),
            )
        ],
        totals=[],
        supply_bill=[
            BudgetSupplyBillData(
                report_slug="bill-1",
                title="APPROPRIATION BILL",
                stages=[BillStage.SECOND_READING_ORDER],
                sitting_date=date(1999, 11, 9),
            )
        ],
        statement_in_bill_reading=BudgetDebateData(
            report_slug="bill-1", sitting_date=date(1999, 11, 9)
        ),
    )

    assert _get_budget_root_lines(tmp_path, monkeypatch, budget) == [
        "<main data-page-text>",
        "<h1>Budget 2000</h1>",
        "<p>The record names 2000 as the year covered.</p>",
        "<h2>Budget Statement</h2>",
        "<ul>",
        '<li>The Budget speech was made in a <a href="/reports/bill-1">reading of the Appropriation Bill</a>.<br>9 November 1999</li>',
        "</ul>",
        "<h2>Committee of Supply, Estimates</h2>",
        "<ul>",
        '<li>Head 0601, <a href="/reports/budget-1">1 March 2000</a></li>',
        "</ul>",
        "<h2>Committee of Supply, Development Estimates</h2>",
        "<ul>",
        '<li>Head D 20, <a href="/reports/budget-1">1 March 2000</a></li>',
        "</ul>",
        "<h2>Supply Bill</h2>",
        "<ul>",
        '<li>Second reading<br><a href="/reports/bill-1">9 November 1999</a></li>',
        "</ul>",
        *_BUDGET_YEAR_LINES,
        "</main>",
    ]


def _get_budget_with(**fields: object) -> GetBudgetResponse:
    return GetBudgetResponse(
        financial_year=2000,
        period_printed=None,
        first_sitting_date=date(2000, 3, 1),
        previous_financial_year=None,
        next_financial_year=None,
        statements=[],
        vote_on_account=None,
        head_sections=[],
        totals=[],
        supply_bill=[],
        statement_in_bill_reading=None,
    ).model_copy(update=fields)


def _get_budget_total(side: BudgetSide, paper_printed: str) -> BudgetTotalData:
    return BudgetTotalData(
        side=side,
        amount_printed="$1",
        paper_printed=paper_printed,
        report_slug="budget-1",
        wording_printed=None,
    )


@pytest.mark.parametrize(
    ("first_print", "second_print"),
    [
        ("Cmd 32 of 2025", "Cmd. 32 of 2025"),
        ("Cmd. 6 of 1982", "Cmd.6 of 1982"),
    ],
)
def test_a_budget_page_shows_a_paper_printed_two_ways_once(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    first_print: str,
    second_print: str,
) -> None:
    budget = _get_budget_with(
        totals=[
            _get_budget_total(BudgetSide.MAIN, first_print),
            _get_budget_total(BudgetSide.DEVELOPMENT, second_print),
        ]
    )

    root_lines = _get_budget_root_lines(tmp_path, monkeypatch, budget)

    assert [line for line in root_lines if " in Paper " in line] == [
        f"<p>Estimates in Paper {first_print}</p>"
    ]


def test_a_budget_page_names_the_paper_of_the_development_estimates_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    budget = _get_budget_with(
        totals=[
            _get_budget_total(BudgetSide.MAIN, "Cmd. 26 of 1966"),
            _get_budget_total(BudgetSide.DEVELOPMENT, "Cmd. 27 of 1966"),
        ]
    )

    root_lines = _get_budget_root_lines(tmp_path, monkeypatch, budget)

    assert [line for line in root_lines if " in Paper " in line] == [
        "<p>Estimates in Paper Cmd. 26 of 1966</p>",
        "<p>Development Estimates in Paper Cmd. 27 of 1966</p>",
    ]


@pytest.mark.parametrize(
    ("financial_year", "heading_lines"),
    [
        (
            2006,
            [
                "<h2>Totals voted</h2>",
                "<p>Parliament&#x27;s online record has no text for the last Committee of Supply debate on 9 March 2006. The totals are usually printed there.</p>",
            ],
        ),
        (2005, []),
    ],
)
def test_a_budget_page_says_why_2006_has_no_totals(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    financial_year: int,
    heading_lines: list[str],
) -> None:
    budget = _get_budget_with(
        financial_year=financial_year,
        first_sitting_date=date(financial_year, 3, 1),
    )

    root_lines = _get_budget_root_lines(tmp_path, monkeypatch, budget)

    assert root_lines == [
        "<main data-page-text>",
        "<h1>Budget 2000</h1>",
        *heading_lines,
        *_BUDGET_YEAR_LINES,
        "</main>",
    ]


@pytest.mark.parametrize(
    ("first_sitting_date", "period_lines"),
    [
        (date(1999, 12, 1), ["<p>The record names 2000 as the year covered.</p>"]),
        (date(2000, 3, 1), []),
    ],
)
def test_a_budget_page_names_its_year_only_where_it_began_the_year_before(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    first_sitting_date: date,
    period_lines: list[str],
) -> None:
    budget = _get_budget_with(first_sitting_date=first_sitting_date)

    root_lines = _get_budget_root_lines(tmp_path, monkeypatch, budget)

    assert root_lines == [
        "<main data-page-text>",
        "<h1>Budget 2000</h1>",
        *period_lines,
        *_BUDGET_YEAR_LINES,
        "</main>",
    ]


def test_a_budget_page_shows_a_vote_on_account_before_any_head_debate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    budget = _get_budget_with(
        vote_on_account=BudgetVoteOnAccountData(
            reports=[
                BudgetDebateData(report_slug="budget-1", sitting_date=date(2000, 3, 1))
            ]
        )
    )

    root_lines = _get_budget_root_lines(tmp_path, monkeypatch, budget)

    assert root_lines[2:-1] == [
        "<h2>Committee of Supply</h2>",
        "<ul>",
        '<li>Vote on account<br><a href="/reports/budget-1">1 March 2000</a></li>',
        "</ul>",
        *_BUDGET_YEAR_LINES,
    ]


def test_a_budget_page_links_every_year(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    budget = _get_budget_with()

    root_lines = _get_budget_root_lines(tmp_path, monkeypatch, budget)

    assert root_lines[2:-1] == [*_BUDGET_YEAR_LINES]


def test_a_budget_head_page_carries_every_section_and_link(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    budget_head = GetBudgetHeadResponse(
        financial_year=2026,
        head_code="V",
        head_printed="V",
        body_printed="MINISTRY OF <TRADE>",
        debates=[
            BudgetDebateData(
                report_slug=report_slug, sitting_date=date(2026, 3, sitting_day)
            )
            for report_slug, sitting_day in (
                ("budget-1", 2),
                ("budget-2", 2),
                ("budget-3", 3),
            )
        ],
        subject_raisers=[
            BudgetSubjectRaiserData(
                person_id=7,
                person_slug="tan-ah-kow",
                name="Tan Ah Kow",
                subjects=[
                    BudgetSubjectData(
                        title="Trade & jobs",
                        report_slug="budget-1",
                        speech_ordinal=4,
                        anchor="trade jobs",
                    ),
                    BudgetSubjectData(
                        title="Ports",
                        report_slug="budget-3",
                        speech_ordinal=2,
                        anchor="ports",
                    ),
                ],
            )
        ],
        office_holders=[
            BudgetOfficeHolderData(
                person_id=None,
                person_slug="",
                name="The Minister for Trade",
                office_printed="Minister for Trade",
            )
        ],
        members=[],
        votes=[
            BudgetVoteData(
                side=BudgetSide.MAIN,
                amount_printed="$1",
                head_printed=None,
                is_figure_misprinted=False,
            ),
            BudgetVoteData(
                side=BudgetSide.DEVELOPMENT,
                amount_printed="$2",
                head_printed="0",
                is_figure_misprinted=True,
            ),
        ],
    )

    def get_budget_head(
        financial_year: int, head_code: str, session: Session
    ) -> GetBudgetHeadResponse:
        assert (financial_year, head_code) == (2026, "v")
        return budget_head

    monkeypatch.setattr(budget_service, "get_budget_head", get_budget_head)
    client = _get_client(
        tmp_path,
        monkeypatch,
        _get_budget_preview().model_copy(update={"path": "/budgets/2026/head-v"}),
    )

    assert _get_root_contents(client.get("/budgets/2026/head-v").text).split("\n") == [
        "<main data-page-text>",
        "<h1>MINISTRY OF &lt;TRADE&gt;</h1>",
        '<p><a href="/budgets/2026">Budget 2026</a></p>',
        "<p>Head V</p>",
        '<p>Debated on <a href="/reports/budget-1">2 March 2026</a> and <a href="/reports/budget-3">3 March 2026</a></p>',
        "<h2>MPs who raised subjects</h2>",
        "<ul>",
        '<li><a href="/people/7-tan-ah-kow">Tan Ah Kow</a><br><a href="/reports/budget-1?s=4&amp;q=trade+jobs">Trade &amp; jobs</a><br><a href="/reports/budget-3?s=2&amp;q=ports">Ports</a></li>',
        "</ul>",
        "<h2>Office holders who spoke</h2>",
        "<ul>",
        "<li>The Minister for Trade<br>Minister for Trade</li>",
        "</ul>",
        "<h2>Sums voted</h2>",
        "<ul>",
        "<li>Main Estimates, $1</li>",
        "<li>Development Estimates, $2<br>Parliament&#x27;s copy gives this figure as shown.<br>This sum belongs here, though the record gives Head 0 (zero) instead.</li>",
        "</ul>",
        "</main>",
    ]


def test_a_head_page_with_no_subjects_lists_who_spoke() -> None:
    budget_head = GetBudgetHeadResponse(
        financial_year=1963,
        head_code="13",
        head_printed="13",
        body_printed=None,
        debates=[],
        subject_raisers=[],
        office_holders=[],
        members=[
            BudgetHeadSpeakerData(
                person_id=7, person_slug="tan-ah-kow", name="Tan Ah Kow"
            ),
            BudgetHeadSpeakerData(person_id=None, person_slug="", name="Mr <Poh>"),
        ],
        votes=[],
    )

    assert page_text._get_budget_head_html(budget_head).split("\n")[-6:] == [
        "<h2>Members who spoke</h2>",
        "<ul>",
        '<li><a href="/people/7-tan-ah-kow">Tan Ah Kow</a></li>',
        "<li>Mr &lt;Poh&gt;</li>",
        "</ul>",
        "</main>",
    ]


@pytest.mark.parametrize(
    ("sso_code", "budget_lines"),
    [
        ("SA2026", ['<p><a href="/budgets/2026">Budget 2026</a></p>']),
        ("SSA2026", []),
        ("SA1965-N1", []),
    ],
)
def test_the_text_of_a_main_supply_act_page_links_its_budget(
    sso_code: str, budget_lines: list[str]
) -> None:
    act = GetActResponse(
        sso_code=sso_code,
        title="Supply Act",
        sso_url="https://sso.example/Act",
        repeal_status=None,
        repeal_date=None,
        entries=[],
        bill=None,
        bills=[],
    )

    act_html = page_text._get_act_html(act)

    assert [line for line in act_html.split("\n") if "/budgets/" in line] == (
        budget_lines
    )


# NOTE: the same cases as formatRoundedShare in app/src/lib/format.test.ts
@pytest.mark.parametrize(
    ("numerator", "denominator", "label"),
    [
        (898, 1000, "90%"),
        (892, 1000, "90%"),
        (926, 1000, "95%"),
        (874, 1000, "85%"),
        (825, 1000, "85%"),
        (925, 1000, "95%"),
    ],
)
def test_the_coverage_share_rounds_to_the_nearest_five(
    numerator: int, denominator: int, label: str
) -> None:
    assert page_text._get_coverage_percent_label(numerator, denominator) == label


@pytest.mark.parametrize(
    ("get_item_html", "result"),
    [
        (
            page_text._get_speech_match_item_html,
            _get_speech_match("bill-818", "SUPPLY BILL", 3, "", "text"),
        ),
        (
            page_text._get_report_match_item_html,
            _get_report_match("bill-818", "SUPPLY BILL"),
        ),
        (
            page_text._get_report_words_match_item_html,
            _get_report_words_match("bill-818", "SUPPLY BILL", None),
        ),
    ],
)
def test_a_search_result_links_its_title_with_the_printed_subtitle(
    get_item_html: Callable[..., str], result: BaseModel
) -> None:
    item_html = get_item_html(
        result.model_copy(update={"subtitle": "(Paper Cmd. 1 of 2011) & more"}), "tax"
    )

    assert ">SUPPLY BILL (Paper Cmd. 1 of 2011) &amp; more</a>" in item_html
