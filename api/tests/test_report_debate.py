from datetime import datetime
from typing import Optional

import pytest
from sqlmodel import Session

from database.report import Report
from database.report_link import ReportLink
from database.speech import Speech
from enums import ReportLinkType, ReportType
from middleware import report_debate as report_debate_middleware
from middleware import takedown
from settings import settings
from utils.report_debate import (
    get_debate_title_key,
    is_debate_report,
    is_debate_resumed_line,
)

_REPORT_ID_SUFFIX = "#"
_GATE_SETTING_NAME = "is_report_link_endpoints_enabled"


@pytest.mark.parametrize(
    ("title", "expected_key"),
    [
        ("RETUNING THE CPF", "retuning cpf"),
        ("RETUNING OF CPF", "retuning cpf"),
        ("APPENDIX - RETUNING THE CPF", "retuning cpf"),
        ("Appendix: Retuning the CPF", "retuning cpf"),
        ("Debate on President’s Address", "debate on president s address"),
        ("Debate on President's Address", "debate on president s address"),
        ("Debate on the President's Address", "debate on president s address"),
        ("ANNUAL BUDGET STATEMENT", "annual budget statement"),
        ("APPENDICES - ANNUAL BUDGET STATEMENT", "annual budget statement"),
        ("APPENDIXES - ANNUAL BUDGET STATEMENT", "annual budget statement"),
        ("APPENDICES TO ANNUAL BUDGET STATEMENT", "annual budget statement"),
        ("DEBATE ON ANNUAL BUDGET STATEMENT", "annual budget statement"),
        (
            "A Sustainable Population for a Dynamic Singapore",
            "a sustainable population for a dynamic singapore",
        ),
        ("Appendices", ""),
    ],
)
def test_a_title_key_sets_aside_case_punctuation_the_of_and_a_leading_appendix(
    title: str, expected_key: str
) -> None:
    assert get_debate_title_key(title) == expected_key


def test_a_title_that_differs_by_another_word_has_a_different_key() -> None:
    assert get_debate_title_key("DEBATE ON PRESIDENT'S SPEECH") != get_debate_title_key(
        "DEBATE ON PRESIDENT'S ADDRESS"
    )


@pytest.mark.parametrize(
    "report_type",
    [
        ReportType.MOTION,
        ReportType.MINISTERIAL_STATEMENT,
        ReportType.PRESIDENT_ADDRESS,
    ],
)
def test_a_motion_statement_or_presidents_address_may_be_part_of_a_debate(
    report_type: ReportType,
) -> None:
    assert is_debate_report(report_type, "Any title")


@pytest.mark.parametrize(
    "title",
    [
        "Annual Budget Statement",
        "DEBATE ON ANNUAL BUDGET STATEMENT",
        "APPENDIX - ANNUAL BUDGET STATEMENT",
    ],
)
def test_the_budget_statement_and_its_debate_may_be_part_of_a_debate(
    title: str,
) -> None:
    assert is_debate_report(ReportType.BUDGET, title)


@pytest.mark.parametrize(
    "title",
    [
        "COMMITTEE OF SUPPLY – HEAD I",
        "HEAD O - MINISTRY OF HEALTH",
        "BUDGET, MINISTRY OF EDUCATION",
        "Estimates of Expenditure for the Financial Year 1 April 2023 to 31 March 2024",
    ],
)
def test_a_head_of_expenditure_is_no_part_of_a_debate(title: str) -> None:
    assert not is_debate_report(ReportType.BUDGET, title)


def test_a_report_of_another_type_is_no_part_of_a_debate() -> None:
    assert not is_debate_report(ReportType.BILL, "RETUNING THE CPF")


@pytest.mark.parametrize(
    ("report_type", "title"),
    [
        (ReportType.MISCELLANEOUS, "GOVERNOR'S ADDRESS"),
        (ReportType.MISCELLANEOUS, "DEBATE ON GOVERNOR'S ADDRESS"),
        (ReportType.MISCELLANEOUS, "DEBATE ON THE GOVERNOR'S ADDRESS"),
        (ReportType.MISCELLANEOUS, "GOVERNOR'S SPEECH"),
        (ReportType.YANG_DI_MESSAGE, "YANG DI-PERTUAN NEGARA'S SPEECH"),
        (ReportType.YANG_DI_MESSAGE, "APPENDIX - YANG DI-PERTUAN NEGARA'S SPEECH"),
        (
            ReportType.YANG_DI_MESSAGE,
            "YANG DI-PERTUAN NEGARA'S SPEECH (DEBATE ON THE ADDRESS) (THIRD DAY)",
        ),
    ],
)
def test_a_report_titled_as_the_speech_that_opened_a_session_may_be_part_of_a_debate(
    report_type: ReportType, title: str
) -> None:
    assert is_debate_report(report_type, title)


@pytest.mark.parametrize(
    ("report_type", "title"),
    [
        (ReportType.MISCELLANEOUS, "MESSAGES FROM THE GOVERNOR"),
        (ReportType.MISCELLANEOUS, "ADJOURNMENT"),
        (ReportType.MISCELLANEOUS, "ACKNOWLEDGEMENT TO THE CHAIR"),
        (
            ReportType.MISCELLANEOUS,
            "VISIT OF THE HON. SENATOR DATO' CHAN CHOON TAK AND MEMBERS OF THE DEWAN NEGARA MALAYSIA",
        ),
        (ReportType.YANG_DI_MESSAGE, "MESSAGE FROM THE YANG DI-PERTUAN NEGARA"),
    ],
)
def test_another_miscellaneous_report_or_message_is_no_part_of_a_debate(
    report_type: ReportType, title: str
) -> None:
    assert not is_debate_report(report_type, title)


def _get_report(
    slug: str,
    report_type: ReportType,
    title: str,
    sitting_date: str,
    printed_place: Optional[int],
    row_id: int,
) -> Report:
    return Report(
        id=row_id,
        volume_number=1,
        parliament_number=1,
        sitting_date=datetime.fromisoformat(sitting_date),
        speech_number=row_id,
        printed_place=printed_place,
        title=title,
        report_id=slug + _REPORT_ID_SUFFIX,
        report_type=report_type,
        report_version="1",
    )


def _get_continuation(source_slug: str, target_slug: str) -> ReportLink:
    return ReportLink(
        id=1,
        link_type=ReportLinkType.CONTINUATION,
        printed_citation="Resumption of Debate",
        source_report_id=source_slug + _REPORT_ID_SUFFIX,
        target_report_id=target_slug + _REPORT_ID_SUFFIX,
    )


def _stub_reads(
    monkeypatch: pytest.MonkeyPatch,
    reports: list[Report],
    report_links: list[ReportLink],
    resumed_slugs: tuple[str, ...] = (),
) -> None:
    class _FakeSpeech:
        def __init__(self, session: Session):
            pass

        def get_all_first_by_report_ids(self, report_ids: list[int]) -> list[Speech]:
            return [
                Speech(
                    id=report.id,
                    report_id=report.id,
                    sitting_date=report.sitting_date,
                    report_type=report.report_type,
                    ordinal=1,
                    transcript="Debate resumed."
                    if report.report_id.removesuffix(_REPORT_ID_SUFFIX) in resumed_slugs
                    else "Mr Speaker, I beg to move.",
                )
                for report in reports
                if report.id in report_ids
            ]

    class _FakeReport:
        def __init__(self, session: Session):
            pass

        def get_all_by_report_ids(self, report_ids: list[str]) -> list[Report]:
            return [report for report in reports if report.report_id in report_ids]

        def get_all_by_sitting_dates_and_report_types(
            self,
            sitting_dates: list[datetime],
            report_types: tuple[ReportType, ...],
        ) -> list[Report]:
            return sorted(
                (
                    report
                    for report in reports
                    if report.sitting_date in sitting_dates
                    and report.report_type in report_types
                ),
                key=lambda report: (
                    report.sitting_date,
                    report.printed_place is None,
                    report.printed_place or 0,
                    report.speech_number,
                    report.id,
                ),
            )

    class _FakeReportLink:
        def __init__(self, session: Session):
            pass

        def get_all_by_source_or_target_report_ids_and_link_type(
            self, report_ids: list[str], link_type: ReportLinkType
        ) -> list[ReportLink]:
            return [
                report_link
                for report_link in report_links
                if (
                    report_link.source_report_id in report_ids
                    or report_link.target_report_id in report_ids
                )
                and report_link.link_type == link_type
            ]

    monkeypatch.setattr(report_debate_middleware, "CRUDReport", _FakeReport)
    monkeypatch.setattr(report_debate_middleware, "CRUDReportLink", _FakeReportLink)
    monkeypatch.setattr(report_debate_middleware, "CRUDSpeech", _FakeSpeech)
    monkeypatch.setattr(takedown, "_TAKEN_DOWN_REPORT_SLUGS", [])
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, True)


def _get_debate_slugs(viewed: Report, reports: list[Report]) -> Optional[list[str]]:
    debate_reports = report_debate_middleware.get_report_debate_reports(
        viewed,
        [report for report in reports if report.sitting_date == viewed.sitting_date],
        Session(),
    )
    if debate_reports is None:
        return None
    return [
        report.report_id.removesuffix(_REPORT_ID_SUFFIX) for report in debate_reports
    ]


_CPF_TITLE = "RETUNING THE CPF"
_CPF_APPENDIX_TITLE = "APPENDIX - RETUNING THE CPF"


def _get_cpf_reports() -> list[Report]:
    statement = ReportType.MINISTERIAL_STATEMENT
    motion = ReportType.MOTION
    return [
        _get_report("statement-day-1", statement, _CPF_TITLE, "2003-08-28", 11082, 1),
        _get_report("motion-day-1", motion, _CPF_TITLE, "2003-08-28", 16652, 2),
        _get_report(
            "adjournment-day-1", motion, "ADJOURNMENT OF DEBATE", "2003-08-28", 39042, 3
        ),
        _get_report("motion-day-2", motion, _CPF_TITLE, "2003-08-29", 4986, 4),
        _get_report("deputy-day-2", motion, "RETUNING OF CPF", "2003-08-29", 18762, 5),
        _get_report(
            "appendix-day-2", motion, _CPF_APPENDIX_TITLE, "2003-08-29", 46787, 6
        ),
        _get_report("motion-day-3", motion, _CPF_TITLE, "2003-09-01", 1309, 7),
        _get_report(
            "appendix-day-3", motion, _CPF_APPENDIX_TITLE, "2003-09-01", 42646, 8
        ),
        _get_report("statement-day-4", statement, _CPF_TITLE, "2003-09-02", 945, 9),
    ]


def _get_cpf_links() -> list[ReportLink]:
    return [
        _get_continuation("motion-day-2", "motion-day-1"),
        _get_continuation("motion-day-3", "motion-day-1"),
        _get_continuation("statement-day-4", "motion-day-1"),
    ]


_CPF_DEBATE_SLUGS = (
    "statement-day-1",
    "motion-day-1",
    "motion-day-2",
    "deputy-day-2",
    "appendix-day-2",
    "motion-day-3",
    "appendix-day-3",
    "statement-day-4",
)


@pytest.mark.parametrize("viewed_slug", _CPF_DEBATE_SLUGS)
def test_every_report_of_the_cpf_debate_sees_the_same_eight_reports_oldest_first(
    monkeypatch: pytest.MonkeyPatch, viewed_slug: str
) -> None:
    reports = _get_cpf_reports()
    _stub_reads(monkeypatch, reports, _get_cpf_links())
    viewed = next(
        report
        for report in reports
        if report.report_id == viewed_slug + _REPORT_ID_SUFFIX
    )

    assert _get_debate_slugs(viewed, reports) == list(_CPF_DEBATE_SLUGS)


def test_a_report_with_another_title_on_a_debate_day_sees_no_timeline(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    reports = _get_cpf_reports()
    _stub_reads(monkeypatch, reports, _get_cpf_links())
    adjournment = next(
        report for report in reports if report.title == "ADJOURNMENT OF DEBATE"
    )

    assert _get_debate_slugs(adjournment, reports) is None


def test_a_motion_debate_of_two_days_joins_its_same_day_part(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    title = "An Artificial Intelligence (AI) Transition with No Jobless Growth"
    motion = ReportType.MOTION
    reports = [
        _get_report("motion-2970", motion, title, "2026-05-05", 16, 1),
        _get_report("motion-2976", motion, title, "2026-05-06", 14, 2),
        _get_report("motion-2978", motion, title, "2026-05-06", 16, 3),
        _get_report("adjournment", motion, "Adjournment", "2026-05-06", 18, 4),
    ]
    _stub_reads(monkeypatch, reports, [_get_continuation("motion-2976", "motion-2970")])

    assert _get_debate_slugs(reports[2], reports) == [
        "motion-2970",
        "motion-2976",
        "motion-2978",
    ]


def test_a_chain_of_links_from_the_fifth_day_back_to_the_first_gives_the_whole_debate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    title = "A Sustainable Population for A Dynamic Singapore"
    motion = ReportType.MOTION
    days = [
        ("2013-02-04", ["motion-86", "motion-88"]),
        ("2013-02-05", ["motion-89", "motion-91", "motion-93"]),
        ("2013-02-06", ["motion-281", "motion-283"]),
        ("2013-02-07", ["motion-95", "motion-97", "motion-99"]),
        ("2013-02-08", ["motion-102", "motion-104", "motion-106"]),
    ]
    reports = [
        _get_report(
            slug,
            motion,
            title if sitting_date != "2013-02-08" else title.replace("A D", "a D"),
            sitting_date,
            index * 2,
            index,
        )
        for sitting_date, slugs in days
        for index, slug in enumerate(slugs, start=1)
    ]
    links = [
        _get_continuation("motion-89", "motion-88"),
        _get_continuation("motion-281", "motion-93"),
        _get_continuation("motion-95", "motion-281"),
        _get_continuation("motion-102", "motion-95"),
    ]
    _stub_reads(monkeypatch, reports, links)
    expected_slugs = [slug for _, slugs in days for slug in slugs]

    assert _get_debate_slugs(reports[-1], reports) == expected_slugs
    assert _get_debate_slugs(reports[0], reports) == expected_slugs


def test_a_motion_with_no_link_and_no_linked_part_has_no_debate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    motion = ReportType.MOTION
    reports = [
        _get_report("motion-1", motion, "Adjournment", "2026-05-06", 18, 1),
        _get_report("motion-2", motion, "Adjournment", "2026-05-07", 18, 2),
    ]
    _stub_reads(monkeypatch, reports, [])

    assert _get_debate_slugs(reports[0], reports) is None


def test_a_head_of_expenditure_has_no_debate_even_with_a_continuation_link(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    budget = ReportType.BUDGET
    reports = [
        _get_report(
            "head-1", budget, "COMMITTEE OF SUPPLY – HEAD I", "1999-03-10", 5, 1
        ),
        _get_report(
            "head-2", budget, "COMMITTEE OF SUPPLY – HEAD I", "1999-03-11", 5, 2
        ),
    ]
    _stub_reads(monkeypatch, reports, [_get_continuation("head-2", "head-1")])

    assert _get_debate_slugs(reports[0], reports) is None


def test_a_budget_debate_starts_on_the_budget_statement_and_leaves_out_the_heads(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    budget = ReportType.BUDGET
    reports = [
        _get_report(
            "statement", budget, "Annual Budget Statement", "2023-02-14", 22, 1
        ),
        _get_report(
            "debate-1", budget, "Debate on Annual Budget Statement", "2023-02-22", 12, 2
        ),
        _get_report(
            "debate-2", budget, "Debate on Annual Budget Statement", "2023-02-22", 14, 3
        ),
        _get_report(
            "head", budget, "Committee of Supply – Head J", "2023-02-22", 20, 4
        ),
        _get_report(
            "debate-3", budget, "Debate on Annual Budget Statement", "2023-02-23", 9, 5
        ),
    ]
    links = [
        _get_continuation("debate-1", "statement"),
        _get_continuation("debate-3", "statement"),
    ]
    _stub_reads(monkeypatch, reports, links)

    assert _get_debate_slugs(reports[3], reports) is None
    assert _get_debate_slugs(reports[2], reports) == [
        "statement",
        "debate-1",
        "debate-2",
        "debate-3",
    ]


def test_a_link_to_a_bill_report_adds_no_debate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    reports = [
        _get_report("motion-1", ReportType.MOTION, "X", "2004-11-26", 1, 1),
        _get_report("bill-1", ReportType.BILL, "X", "2004-11-25", 1, 2),
    ]
    _stub_reads(monkeypatch, reports, [_get_continuation("motion-1", "bill-1")])

    assert _get_debate_slugs(reports[0], reports) is None


def test_a_taken_down_report_stays_out_and_so_does_a_link_to_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    motion = ReportType.MOTION
    reports = [
        _get_report("motion-1", motion, "X", "2020-01-01", 1, 1),
        _get_report("motion-2", motion, "X", "2020-01-02", 1, 2),
        _get_report("motion-3", motion, "X", "2020-01-03", 1, 3),
    ]
    links = [
        _get_continuation("motion-2", "motion-1"),
        _get_continuation("motion-3", "motion-1"),
    ]
    _stub_reads(monkeypatch, reports, links)
    monkeypatch.setattr(
        report_debate_middleware,
        "is_report_slug_taken_down",
        lambda report_slug: report_slug == "motion-2" + _REPORT_ID_SUFFIX,
    )

    assert _get_debate_slugs(reports[0], reports) == ["motion-1", "motion-3"]


def test_the_debate_is_none_while_the_report_link_setting_is_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    reports = _get_cpf_reports()
    _stub_reads(monkeypatch, reports, _get_cpf_links())
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, False)

    assert _get_debate_slugs(reports[1], reports) is None


def test_a_debate_day_report_titled_as_the_budget_statement_joins_the_debate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    budget = ReportType.BUDGET
    reports = [
        _get_report("statement", budget, "ANNUAL BUDGET STATEMENT", "2006-02-17", 5, 1),
        _get_report(
            "debate", budget, "DEBATE ON ANNUAL BUDGET STATEMENT", "2006-02-27", 7, 2
        ),
        _get_report(
            "later-part", budget, "ANNUAL BUDGET STATEMENT", "2006-02-27", 9, 3
        ),
    ]
    _stub_reads(monkeypatch, reports, [_get_continuation("debate", "statement")])

    for report in reports:
        assert _get_debate_slugs(report, reports) == [
            "statement",
            "debate",
            "later-part",
        ]


def test_a_debate_on_the_speech_that_opened_a_session_has_a_timeline(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    yang_di_message = ReportType.YANG_DI_MESSAGE
    president_address = ReportType.PRESIDENT_ADDRESS
    title = "YANG DI-PERTUAN NEGARA'S SPEECH"
    third_day_title = f"{title} (DEBATE ON THE ADDRESS) (THIRD DAY)"
    reports = [
        _get_report("speech", yang_di_message, title, "1961-10-31", 5, 1),
        _get_report("day-1", yang_di_message, title, "1961-12-19", 12, 2),
        _get_report("day-2", president_address, title, "1961-12-20", 8, 3),
        _get_report("day-3", yang_di_message, third_day_title, "1961-12-21", 16, 4),
        _get_report("day-3-later", yang_di_message, title, "1961-12-21", 245, 5),
        _get_report(
            "appendix", yang_di_message, f"APPENDIX - {title}", "1961-12-21", 300, 6
        ),
        _get_report(
            "other-business",
            ReportType.MISCELLANEOUS,
            "ADJOURNMENT",
            "1961-12-21",
            400,
            7,
        ),
    ]
    links = [
        _get_continuation("day-2", "day-1"),
        _get_continuation("day-3", "day-1"),
        _get_continuation("day-3-later", "day-1"),
    ]
    _stub_reads(monkeypatch, reports, links)
    expected_slugs = ["day-1", "day-2", "day-3", "day-3-later", "appendix"]

    assert _get_debate_slugs(reports[1], reports) == expected_slugs
    assert _get_debate_slugs(reports[5], reports) == expected_slugs
    assert _get_debate_slugs(reports[0], reports) is None
    assert _get_debate_slugs(reports[6], reports) is None


@pytest.mark.parametrize(
    ("transcript", "is_expected_resumed"),
    [
        ("Debate resumed.", True),
        ("Debate resumed", True),
        ("[_Debate resumed._]", True),
        ("Debate resumed on Question.", False),
        ("Order read for resumption of debate.", False),
    ],
)
def test_only_the_line_debate_resumed_alone_marks_a_later_part(
    transcript: str, is_expected_resumed: bool
) -> None:
    assert is_debate_resumed_line(transcript) is is_expected_resumed


def test_a_motion_debated_in_parts_on_one_day_joins_them_with_the_opening_part_first(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    motion = ReportType.MOTION
    title = "Committee of Privileges Report"
    reports = [
        _get_report("motion-1811", motion, title, "2022-02-15", 16, 2),
        _get_report("motion-1809", motion, title, "2022-02-15", None, 1),
        _get_report("motion-1813", motion, title, "2022-02-15", None, 3),
        _get_report("other", motion, "Adjournment", "2022-02-15", None, 4),
    ]
    _stub_reads(monkeypatch, reports, [], ("motion-1811", "motion-1813"))

    for report in reports[:3]:
        assert _get_debate_slugs(report, reports) == [
            "motion-1809",
            "motion-1811",
            "motion-1813",
        ]
    assert _get_debate_slugs(reports[3], reports) is None


@pytest.mark.parametrize("resumed_slugs", [(), ("motion-1", "motion-2")])
def test_two_motions_of_one_title_on_one_day_stay_apart_without_an_opening_and_a_resumed_part(
    monkeypatch: pytest.MonkeyPatch, resumed_slugs: tuple[str, ...]
) -> None:
    motion = ReportType.MOTION
    reports = [
        _get_report("motion-1", motion, "Adjournment", "2026-05-06", 18, 1),
        _get_report("motion-2", motion, "Adjournment", "2026-05-06", 20, 2),
    ]
    _stub_reads(monkeypatch, reports, [], resumed_slugs)

    assert _get_debate_slugs(reports[0], reports) is None
