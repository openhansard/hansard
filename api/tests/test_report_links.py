from datetime import datetime
from typing import Optional

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from database.report import Report
from database.report_link import ReportLink
from enums import ReportLinkRelation, ReportLinkType, ReportType
from exceptions.base import ERRORS, ErrorCode
from main import app
from middleware import report_link as report_link_middleware
from middleware import takedown
from services import report as report_service
from settings import settings

_REPORT_LINKS_PATH = "/reports/some-slug/links"
_GATE_SETTING_NAME = "is_report_link_endpoints_enabled"
_VIEWED_SLUG = "viewed-1"
_OTHER_SLUG = "other-1"
_REPORT_ID_SUFFIX = "#"
_SITTING_DATE = datetime(1986, 3, 7)
_LATER_SITTING_DATE = datetime(1986, 3, 10)
_VIEWED_CITATION = "see the viewed report's citation"
_OTHER_CITATION = "see the other report's citation"


def test_the_report_links_endpoint_answers_404_while_the_setting_is_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, False)

    response = TestClient(app).get(_REPORT_LINKS_PATH)

    assert response.status_code == ERRORS[ErrorCode.ENDPOINT_NOT_FOUND].status_code
    assert response.json()["detail"]["error_code"] == ErrorCode.ENDPOINT_NOT_FOUND


def test_a_query_parameter_cannot_turn_the_report_links_endpoint_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, False)

    response = TestClient(app).get(
        _REPORT_LINKS_PATH, params={_GATE_SETTING_NAME: "true"}
    )

    assert response.status_code == ERRORS[ErrorCode.ENDPOINT_NOT_FOUND].status_code


def _get_report(
    slug: str,
    report_type: ReportType = ReportType.ORAL_ANSWER,
    sitting_date: datetime = _SITTING_DATE,
) -> Report:
    return Report(
        id=1,
        volume_number=1,
        parliament_number=1,
        sitting_date=sitting_date,
        speech_number=1,
        title=f"title of {slug}",
        report_id=slug + _REPORT_ID_SUFFIX,
        report_type=report_type,
        report_version="1",
    )


def _get_report_link(
    source_slug: str,
    target_slug: str,
    link_type: ReportLinkType,
    printed_citation: str,
) -> ReportLink:
    return ReportLink(
        id=1,
        link_type=link_type,
        printed_citation=printed_citation,
        source_report_id=source_slug + _REPORT_ID_SUFFIX,
        target_report_id=target_slug + _REPORT_ID_SUFFIX,
    )


def _stub_reads(
    monkeypatch: pytest.MonkeyPatch,
    reports: list[Report],
    report_links: list[ReportLink],
) -> None:
    class _FakeReport:
        def __init__(self, session: Session):
            pass

        def get_by_report_id(self, report_id: str) -> Optional[Report]:
            for report in reports:
                if report.report_id == report_id:
                    return report
            return None

        def get_all_by_report_ids(self, report_ids: list[str]) -> list[Report]:
            return [report for report in reports if report.report_id in report_ids]

    class _FakeReportLink:
        def __init__(self, session: Session):
            pass

        def get_all_by_source_report_ids(
            self, report_ids: list[str]
        ) -> list[ReportLink]:
            return [
                report_link
                for report_link in report_links
                if report_link.source_report_id in report_ids
            ]

        def get_all_by_source_report_ids_and_link_type(
            self, report_ids: list[str], link_type: ReportLinkType
        ) -> list[ReportLink]:
            return [
                report_link
                for report_link in report_links
                if report_link.source_report_id in report_ids
                and report_link.link_type == link_type
            ]

        def get_all_by_target_report_ids_and_link_type(
            self, report_ids: list[str], link_type: ReportLinkType
        ) -> list[ReportLink]:
            return [
                report_link
                for report_link in report_links
                if report_link.target_report_id in report_ids
                and report_link.link_type == link_type
            ]

    monkeypatch.setattr(report_service, "CRUDReport", _FakeReport)
    monkeypatch.setattr(report_link_middleware, "CRUDReport", _FakeReport)
    monkeypatch.setattr(report_link_middleware, "CRUDReportLink", _FakeReportLink)
    monkeypatch.setattr(takedown, "_TAKEN_DOWN_REPORT_SLUGS", [])


def _get_links(viewed_slug: str = _VIEWED_SLUG) -> list:
    return report_service.get_report_links(viewed_slug, Session()).links


@pytest.mark.parametrize(
    "correction_type", [ReportType.CLARIFICATION, ReportType.WRITTEN_STATEMENT]
)
def test_a_correction_report_corrects_the_report_it_prints_a_link_to(
    monkeypatch: pytest.MonkeyPatch, correction_type: ReportType
) -> None:
    correction = _get_report(_VIEWED_SLUG, correction_type)
    original = _get_report(_OTHER_SLUG)
    _stub_reads(
        monkeypatch,
        [correction, original],
        [
            _get_report_link(
                _VIEWED_SLUG, _OTHER_SLUG, ReportLinkType.CORRECTION, _VIEWED_CITATION
            )
        ],
    )

    links = _get_links()

    assert [link.relation for link in links] == [ReportLinkRelation.CORRECTS]
    assert links[0].report_slug == _OTHER_SLUG
    assert links[0].printed_citation == _VIEWED_CITATION


@pytest.mark.parametrize(
    "correction_type", [ReportType.CLARIFICATION, ReportType.WRITTEN_STATEMENT]
)
def test_the_corrected_report_sees_the_correction_that_links_to_it(
    monkeypatch: pytest.MonkeyPatch, correction_type: ReportType
) -> None:
    original = _get_report(_VIEWED_SLUG)
    correction = _get_report(_OTHER_SLUG, correction_type)
    _stub_reads(
        monkeypatch,
        [original, correction],
        [
            _get_report_link(
                _OTHER_SLUG, _VIEWED_SLUG, ReportLinkType.CORRECTION, _OTHER_CITATION
            )
        ],
    )

    links = _get_links()

    assert [link.relation for link in links] == [ReportLinkRelation.CORRECTED_BY]
    assert links[0].report_slug == _OTHER_SLUG
    assert links[0].printed_citation == _OTHER_CITATION


def test_an_original_that_prints_a_link_to_its_correction_sees_corrected_by(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = _get_report(_VIEWED_SLUG)
    correction = _get_report(_OTHER_SLUG, ReportType.CLARIFICATION)
    _stub_reads(
        monkeypatch,
        [original, correction],
        [
            _get_report_link(
                _VIEWED_SLUG, _OTHER_SLUG, ReportLinkType.CORRECTION, _VIEWED_CITATION
            )
        ],
    )

    assert [link.relation for link in _get_links()] == [ReportLinkRelation.CORRECTED_BY]
    assert [link.relation for link in _get_links(_OTHER_SLUG)] == [
        ReportLinkRelation.CORRECTS
    ]


@pytest.mark.parametrize("viewed_slug", [_VIEWED_SLUG, _OTHER_SLUG])
def test_a_correction_printed_both_ways_returns_once_with_the_viewed_reports_citation(
    monkeypatch: pytest.MonkeyPatch, viewed_slug: str
) -> None:
    correction = _get_report(_VIEWED_SLUG, ReportType.CLARIFICATION)
    original = _get_report(_OTHER_SLUG)
    _stub_reads(
        monkeypatch,
        [correction, original],
        [
            _get_report_link(
                _VIEWED_SLUG, _OTHER_SLUG, ReportLinkType.CORRECTION, _VIEWED_CITATION
            ),
            _get_report_link(
                _OTHER_SLUG, _VIEWED_SLUG, ReportLinkType.CORRECTION, _OTHER_CITATION
            ),
        ],
    )
    viewed_citation = {
        _VIEWED_SLUG: _VIEWED_CITATION,
        _OTHER_SLUG: _OTHER_CITATION,
    }[viewed_slug]

    links = _get_links(viewed_slug)

    assert len(links) == 1
    assert links[0].printed_citation == viewed_citation


@pytest.mark.parametrize(
    "printing_slugs",
    [(_VIEWED_SLUG,), (_OTHER_SLUG,), (_VIEWED_SLUG, _OTHER_SLUG)],
)
@pytest.mark.parametrize(
    ("corrected_type", "correcting_type", "correcting_sitting_date"),
    [
        (ReportType.CLARIFICATION, ReportType.WRITTEN_STATEMENT, _SITTING_DATE),
        (ReportType.PERSONAL_EXPLANATION, ReportType.WRITTEN_STATEMENT, _SITTING_DATE),
        (ReportType.CLARIFICATION, ReportType.CLARIFICATION, _LATER_SITTING_DATE),
        (ReportType.WRITTEN_STATEMENT, ReportType.CLARIFICATION, _LATER_SITTING_DATE),
    ],
)
def test_one_correction_report_correcting_another_reads_the_same_whichever_prints_the_link(
    monkeypatch: pytest.MonkeyPatch,
    corrected_type: ReportType,
    correcting_type: ReportType,
    correcting_sitting_date: datetime,
    printing_slugs: tuple[str, ...],
) -> None:
    corrected_report = _get_report(_VIEWED_SLUG, corrected_type)
    correcting_report = _get_report(
        _OTHER_SLUG, correcting_type, correcting_sitting_date
    )
    slug_to_other_slug = {_VIEWED_SLUG: _OTHER_SLUG, _OTHER_SLUG: _VIEWED_SLUG}
    _stub_reads(
        monkeypatch,
        [corrected_report, correcting_report],
        [
            _get_report_link(
                printing_slug,
                slug_to_other_slug[printing_slug],
                ReportLinkType.CORRECTION,
                _VIEWED_CITATION,
            )
            for printing_slug in printing_slugs
        ],
    )

    assert [link.relation for link in _get_links()] == [ReportLinkRelation.CORRECTED_BY]
    assert [link.relation for link in _get_links(_OTHER_SLUG)] == [
        ReportLinkRelation.CORRECTS
    ]


@pytest.mark.parametrize(
    ("is_printed_by_other", "other_relations"),
    [(True, [ReportLinkRelation.REFERS_TO]), (False, [])],
)
@pytest.mark.parametrize(
    ("viewed_type", "other_type"),
    [
        (ReportType.CLARIFICATION, ReportType.CLARIFICATION),
        (ReportType.CLARIFICATION, ReportType.PERSONAL_EXPLANATION),
        (ReportType.WRITTEN_STATEMENT, ReportType.WRITTEN_STATEMENT),
    ],
)
def test_two_correction_reports_of_one_kind_on_one_sitting_claim_no_direction(
    monkeypatch: pytest.MonkeyPatch,
    viewed_type: ReportType,
    other_type: ReportType,
    is_printed_by_other: bool,
    other_relations: list[ReportLinkRelation],
) -> None:
    viewed_link = _get_report_link(
        _VIEWED_SLUG, _OTHER_SLUG, ReportLinkType.CORRECTION, _VIEWED_CITATION
    )
    other_link = _get_report_link(
        _OTHER_SLUG, _VIEWED_SLUG, ReportLinkType.CORRECTION, _OTHER_CITATION
    )
    _stub_reads(
        monkeypatch,
        [_get_report(_VIEWED_SLUG, viewed_type), _get_report(_OTHER_SLUG, other_type)],
        [viewed_link, other_link] if is_printed_by_other else [viewed_link],
    )

    assert [link.relation for link in _get_links()] == [ReportLinkRelation.REFERS_TO]
    assert [link.relation for link in _get_links(_OTHER_SLUG)] == other_relations


@pytest.mark.parametrize(
    "link_type", [ReportLinkType.REPLY, ReportLinkType.CONTINUATION]
)
def test_a_reply_or_continuation_shows_only_on_the_report_that_prints_it(
    monkeypatch: pytest.MonkeyPatch, link_type: ReportLinkType
) -> None:
    printing_report = _get_report(_VIEWED_SLUG)
    linked_report = _get_report(_OTHER_SLUG)
    _stub_reads(
        monkeypatch,
        [printing_report, linked_report],
        [_get_report_link(_VIEWED_SLUG, _OTHER_SLUG, link_type, _VIEWED_CITATION)],
    )
    expected_relation = {
        ReportLinkType.REPLY: ReportLinkRelation.REFERS_TO,
        ReportLinkType.CONTINUATION: ReportLinkRelation.CONTINUES,
    }[link_type]

    assert [link.relation for link in _get_links()] == [expected_relation]
    assert _get_links(_OTHER_SLUG) == []


@pytest.mark.parametrize(
    "link_type",
    [ReportLinkType.CORRECTION, ReportLinkType.REPLY, ReportLinkType.CONTINUATION],
)
def test_a_link_to_a_taken_down_report_is_dropped(
    monkeypatch: pytest.MonkeyPatch, link_type: ReportLinkType
) -> None:
    _stub_reads(
        monkeypatch,
        [_get_report(_VIEWED_SLUG), _get_report(_OTHER_SLUG)],
        [_get_report_link(_VIEWED_SLUG, _OTHER_SLUG, link_type, _VIEWED_CITATION)],
    )
    monkeypatch.setattr(takedown, "_TAKEN_DOWN_REPORT_SLUGS", [_OTHER_SLUG])

    assert _get_links() == []


def test_a_correction_from_a_taken_down_report_is_dropped(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _stub_reads(
        monkeypatch,
        [
            _get_report(_VIEWED_SLUG),
            _get_report(_OTHER_SLUG, ReportType.CLARIFICATION),
        ],
        [
            _get_report_link(
                _OTHER_SLUG, _VIEWED_SLUG, ReportLinkType.CORRECTION, _OTHER_CITATION
            )
        ],
    )
    monkeypatch.setattr(takedown, "_TAKEN_DOWN_REPORT_SLUGS", [_OTHER_SLUG])

    assert _get_links() == []


def test_links_come_in_sitting_date_order_then_slug_order(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    reports = [
        _get_report(_VIEWED_SLUG),
        _get_report("c-late", sitting_date=datetime(1990, 1, 1)),
        _get_report("b-early", sitting_date=datetime(1980, 1, 1)),
        _get_report("b-same-day"),
        _get_report("a-same-day"),
    ]
    _stub_reads(
        monkeypatch,
        reports,
        [
            _get_report_link(
                _VIEWED_SLUG, report.report_id.rstrip("#"), ReportLinkType.REPLY, "x"
            )
            for report in reports[1:]
        ],
    )

    assert [link.report_slug for link in _get_links()] == [
        "b-early",
        "a-same-day",
        "b-same-day",
        "c-late",
    ]


def test_a_report_with_no_links_gives_an_empty_list(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _stub_reads(monkeypatch, [_get_report(_VIEWED_SLUG)], [])

    assert _get_links() == []


_ANSWER_SLUG = "answer-1"
_CORRECTION_SLUG = "correction-1"
_SECOND_CORRECTION_SLUG = "correction-2"
_SECOND_ANSWER_SLUG = "answer-2"


def _stub_question_chain(monkeypatch: pytest.MonkeyPatch) -> None:
    _stub_reads(
        monkeypatch,
        [
            _get_report(_VIEWED_SLUG, ReportType.WRITTEN_ANSWER),
            _get_report(_ANSWER_SLUG, ReportType.ORAL_ANSWER),
            _get_report(_CORRECTION_SLUG, ReportType.WRITTEN_STATEMENT),
        ],
        [
            _get_report_link(
                _VIEWED_SLUG, _ANSWER_SLUG, ReportLinkType.REPLY, _VIEWED_CITATION
            ),
            _get_report_link(
                _CORRECTION_SLUG,
                _ANSWER_SLUG,
                ReportLinkType.CORRECTION,
                _OTHER_CITATION,
            ),
        ],
    )


def test_a_question_sees_the_correction_of_each_report_it_cites_right_after_that_report(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _stub_reads(
        monkeypatch,
        [
            _get_report(_VIEWED_SLUG, ReportType.WRITTEN_ANSWER),
            _get_report(_ANSWER_SLUG, ReportType.ORAL_ANSWER),
            _get_report(_SECOND_ANSWER_SLUG, ReportType.ORAL_ANSWER),
            _get_report(_CORRECTION_SLUG, ReportType.WRITTEN_STATEMENT),
        ],
        [
            _get_report_link(
                _VIEWED_SLUG, _ANSWER_SLUG, ReportLinkType.REPLY, _VIEWED_CITATION
            ),
            _get_report_link(
                _VIEWED_SLUG,
                _SECOND_ANSWER_SLUG,
                ReportLinkType.REPLY,
                _VIEWED_CITATION,
            ),
            _get_report_link(
                _CORRECTION_SLUG,
                _ANSWER_SLUG,
                ReportLinkType.CORRECTION,
                _OTHER_CITATION,
            ),
        ],
    )

    links = _get_links()

    assert [(link.relation, link.report_slug) for link in links] == [
        (ReportLinkRelation.REFERS_TO, _ANSWER_SLUG),
        (ReportLinkRelation.REFERS_TO_CORRECTED_BY, _CORRECTION_SLUG),
        (ReportLinkRelation.REFERS_TO, _SECOND_ANSWER_SLUG),
    ]
    assert links[1].printed_citation == _OTHER_CITATION


def test_the_answer_sees_its_correction_as_corrected_by_and_the_chain_stops_there(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _stub_question_chain(monkeypatch)

    links = _get_links(_ANSWER_SLUG)

    assert [(link.relation, link.report_slug) for link in links] == [
        (ReportLinkRelation.CORRECTED_BY, _CORRECTION_SLUG)
    ]


def test_a_correction_of_the_correction_is_not_followed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _stub_reads(
        monkeypatch,
        [
            _get_report(_VIEWED_SLUG, ReportType.WRITTEN_ANSWER),
            _get_report(_ANSWER_SLUG, ReportType.ORAL_ANSWER),
            _get_report(_CORRECTION_SLUG, ReportType.WRITTEN_STATEMENT),
            _get_report(_SECOND_CORRECTION_SLUG, ReportType.WRITTEN_STATEMENT),
        ],
        [
            _get_report_link(
                _VIEWED_SLUG, _ANSWER_SLUG, ReportLinkType.REPLY, _VIEWED_CITATION
            ),
            _get_report_link(
                _CORRECTION_SLUG,
                _ANSWER_SLUG,
                ReportLinkType.CORRECTION,
                _OTHER_CITATION,
            ),
            _get_report_link(
                _SECOND_CORRECTION_SLUG,
                _CORRECTION_SLUG,
                ReportLinkType.CORRECTION,
                _OTHER_CITATION,
            ),
        ],
    )

    assert [link.report_slug for link in _get_links()] == [
        _ANSWER_SLUG,
        _CORRECTION_SLUG,
    ]


def test_an_answer_that_corrects_another_report_adds_no_answer_correction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _stub_reads(
        monkeypatch,
        [
            _get_report(_VIEWED_SLUG, ReportType.WRITTEN_ANSWER),
            _get_report(_ANSWER_SLUG, ReportType.WRITTEN_STATEMENT),
            _get_report(_CORRECTION_SLUG),
        ],
        [
            _get_report_link(
                _VIEWED_SLUG, _ANSWER_SLUG, ReportLinkType.REPLY, _VIEWED_CITATION
            ),
            _get_report_link(
                _ANSWER_SLUG,
                _CORRECTION_SLUG,
                ReportLinkType.CORRECTION,
                _OTHER_CITATION,
            ),
        ],
    )

    assert [link.relation for link in _get_links()] == [ReportLinkRelation.REFERS_TO]


def test_a_report_that_is_not_a_question_follows_no_reply(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _stub_reads(
        monkeypatch,
        [
            _get_report(_VIEWED_SLUG, ReportType.MOTION),
            _get_report(_ANSWER_SLUG, ReportType.ORAL_ANSWER),
            _get_report(_CORRECTION_SLUG, ReportType.WRITTEN_STATEMENT),
        ],
        [
            _get_report_link(
                _VIEWED_SLUG, _ANSWER_SLUG, ReportLinkType.REPLY, _VIEWED_CITATION
            ),
            _get_report_link(
                _CORRECTION_SLUG,
                _ANSWER_SLUG,
                ReportLinkType.CORRECTION,
                _OTHER_CITATION,
            ),
        ],
    )

    assert [link.relation for link in _get_links()] == [ReportLinkRelation.REFERS_TO]


def test_a_taken_down_answer_correction_is_dropped(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _stub_question_chain(monkeypatch)
    monkeypatch.setattr(takedown, "_TAKEN_DOWN_REPORT_SLUGS", [_CORRECTION_SLUG])

    assert [link.report_slug for link in _get_links()] == [_ANSWER_SLUG]


def test_a_question_whose_answer_is_taken_down_shows_no_answer_or_correction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _stub_question_chain(monkeypatch)
    monkeypatch.setattr(takedown, "_TAKEN_DOWN_REPORT_SLUGS", [_ANSWER_SLUG])

    assert _get_links() == []


def _get_link_lines(
    reports: list[Report], monkeypatch: pytest.MonkeyPatch
) -> dict[str, list]:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, True)
    return report_link_middleware.get_report_id_to_link_lines(reports, Session())


def test_a_search_result_lists_each_cited_report_with_its_correction_then_corrected_by(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    question = _get_report(_VIEWED_SLUG, ReportType.WRITTEN_ANSWER)
    own_correction = _get_report(_SECOND_CORRECTION_SLUG, ReportType.CLARIFICATION)
    _stub_reads(
        monkeypatch,
        [
            question,
            _get_report(_ANSWER_SLUG, ReportType.ORAL_ANSWER),
            _get_report(_OTHER_SLUG, ReportType.ORAL_ANSWER),
            _get_report(_CORRECTION_SLUG, ReportType.WRITTEN_STATEMENT),
            own_correction,
        ],
        [
            _get_report_link(
                _SECOND_CORRECTION_SLUG,
                _VIEWED_SLUG,
                ReportLinkType.CORRECTION,
                _OTHER_CITATION,
            ),
            _get_report_link(
                _CORRECTION_SLUG,
                _ANSWER_SLUG,
                ReportLinkType.CORRECTION,
                _OTHER_CITATION,
            ),
            _get_report_link(
                _VIEWED_SLUG, _ANSWER_SLUG, ReportLinkType.REPLY, _VIEWED_CITATION
            ),
            _get_report_link(
                _VIEWED_SLUG, _OTHER_SLUG, ReportLinkType.REPLY, _VIEWED_CITATION
            ),
        ],
    )

    lines = _get_link_lines([question], monkeypatch)[question.report_id]

    assert [(line.relation, line.report_slug, line.title) for line in lines] == [
        (ReportLinkRelation.REFERS_TO, _ANSWER_SLUG, f"title of {_ANSWER_SLUG}"),
        (
            ReportLinkRelation.REFERS_TO_CORRECTED_BY,
            _CORRECTION_SLUG,
            f"title of {_CORRECTION_SLUG}",
        ),
        (ReportLinkRelation.REFERS_TO, _OTHER_SLUG, f"title of {_OTHER_SLUG}"),
        (
            ReportLinkRelation.CORRECTED_BY,
            _SECOND_CORRECTION_SLUG,
            f"title of {_SECOND_CORRECTION_SLUG}",
        ),
    ]


def test_a_correction_report_in_search_shows_corrects_and_no_continuation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    correction = _get_report(_CORRECTION_SLUG, ReportType.WRITTEN_STATEMENT)
    _stub_reads(
        monkeypatch,
        [correction, _get_report(_ANSWER_SLUG), _get_report(_OTHER_SLUG)],
        [
            _get_report_link(
                _CORRECTION_SLUG,
                _ANSWER_SLUG,
                ReportLinkType.CORRECTION,
                _OTHER_CITATION,
            ),
            _get_report_link(
                _CORRECTION_SLUG,
                _OTHER_SLUG,
                ReportLinkType.CONTINUATION,
                _OTHER_CITATION,
            ),
        ],
    )

    lines = _get_link_lines([correction], monkeypatch)[correction.report_id]

    assert [(line.relation, line.report_slug) for line in lines] == [
        (ReportLinkRelation.CORRECTS, _ANSWER_SLUG)
    ]


def test_a_search_result_that_is_not_a_question_shows_no_refers_to_line(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    motion = _get_report(_VIEWED_SLUG, ReportType.MOTION)
    _stub_reads(
        monkeypatch,
        [motion, _get_report(_ANSWER_SLUG)],
        [_get_report_link(_VIEWED_SLUG, _ANSWER_SLUG, ReportLinkType.REPLY, "x")],
    )

    assert _get_link_lines([motion], monkeypatch)[motion.report_id] == []


def test_search_lines_are_empty_while_the_report_link_setting_is_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    question = _get_report(_VIEWED_SLUG, ReportType.WRITTEN_ANSWER)
    _stub_reads(
        monkeypatch,
        [question, _get_report(_ANSWER_SLUG)],
        [_get_report_link(_VIEWED_SLUG, _ANSWER_SLUG, ReportLinkType.REPLY, "x")],
    )
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, False)

    lines = report_link_middleware.get_report_id_to_link_lines([question], Session())

    assert lines == {question.report_id: []}


def test_a_page_of_search_results_reads_each_link_table_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    questions = [
        _get_report(f"question-{number}", ReportType.WRITTEN_ANSWER)
        for number in range(3)
    ]
    _stub_reads(monkeypatch, questions, [])
    read_count = {"source": 0, "target": 0}

    class _CountingReportLink:
        def __init__(self, session: Session):
            pass

        def get_all_by_source_report_ids(self, report_ids: list[str]) -> list:
            read_count["source"] += 1
            return []

        def get_all_by_target_report_ids_and_link_type(
            self, report_ids: list[str], link_type: ReportLinkType
        ) -> list:
            read_count["target"] += 1
            return []

    monkeypatch.setattr(report_link_middleware, "CRUDReportLink", _CountingReportLink)

    _get_link_lines(questions, monkeypatch)

    assert read_count == {"source": 1, "target": 1}
