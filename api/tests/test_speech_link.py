from datetime import date, datetime
from typing import Optional
from unittest.mock import MagicMock

import pytest
from sqlmodel import Session

from database.report import Report
from database.speech import Speech
from enums import ReportType, SpeechKind, SpeechLinkStatus
from schemas.report import SpeechLinkData
from services import preview as preview_service
from services import report as report_service
from utils.speech_link import (
    get_linked_speech_ordinal,
    get_ordinal_to_anchor_after_note,
    get_speech_anchor,
    get_uncounted_heading_ordinals,
)

_NOTE = "[_Please refer to Vernacular Speech_.] "
_OTHER_TRANSCRIPT = (
    "Mr Speaker, I beg to move, that the Bill be now read a second time."
)


def _get_linked_ordinal(
    ordinal_to_transcript: dict[int, str], speech_ordinal: int, shared_text: str
) -> Optional[int]:
    return get_linked_speech_ordinal(
        {
            ordinal: get_speech_anchor(transcript)
            for ordinal, transcript in ordinal_to_transcript.items()
        },
        get_ordinal_to_anchor_after_note(ordinal_to_transcript),
        frozenset(),
        speech_ordinal,
        get_speech_anchor(get_speech_anchor(shared_text)),
    )


@pytest.mark.parametrize(
    ("speech_ordinal", "stored_text"),
    [
        (
            15,
            "When there is a problem with the power or water supply, people usually know whom to contact for help. But when digital systems or online services are disrupted, many people do not know who to turn to or how long they will have to wait.",
        ),
        (
            104,
            "Mr Speaker, Members have raised many important issues today – how to ensure that our digital infrastructure is secure and resilient, and how to manage its demand for resources.",
        ),
        (
            422,
            "Mr Deputy Speaker, I have two points to raise.",
        ),
        (
            462,
            "Our transport system must be guided by three “safer” priorities to give Singaporeans greater peace of mind: safer devices, safer paths and safer roads.",
        ),
    ],
)
def test_a_link_shared_before_parliament_added_the_vernacular_note_still_lands(
    speech_ordinal: int, stored_text: str
) -> None:
    ordinal_to_transcript = {
        speech_ordinal - 1: _OTHER_TRANSCRIPT,
        speech_ordinal: f"{_NOTE}{stored_text}",
    }

    assert (
        _get_linked_ordinal(ordinal_to_transcript, speech_ordinal, stored_text)
        == speech_ordinal
    )


def test_a_link_to_a_paragraph_that_always_had_the_note_keeps_its_paragraph() -> None:
    noted_transcript = f"{_NOTE}Mr Deputy Speaker, I have two points to raise."
    ordinal_to_transcript = {
        3: "Mr Deputy Speaker, I have two points to raise.",
        8: noted_transcript,
    }

    assert _get_linked_ordinal(ordinal_to_transcript, 8, noted_transcript) == 8


def test_the_anchor_with_the_note_wins_over_a_nearer_paragraph_after_the_note() -> None:
    noted_transcript = f"{_NOTE}Mr Deputy Speaker, I have two points to raise."
    ordinal_to_transcript = {
        7: f"{_NOTE}{_OTHER_TRANSCRIPT}",
        9: noted_transcript,
    }

    assert _get_linked_ordinal(ordinal_to_transcript, 7, noted_transcript) == 9


def test_the_note_in_the_middle_of_a_paragraph_is_not_skipped() -> None:
    shared_text = "Mr Deputy Speaker, I have two points to raise."
    ordinal_to_transcript = {
        5: f"In short, {_NOTE}{shared_text}",
    }

    assert _get_linked_ordinal(ordinal_to_transcript, 5, shared_text) is None


@pytest.mark.parametrize(
    "note",
    [
        "[Please refer to Vernacular Speech.]_ ",
        "_[_Please refer to Vernacular Speech_.] ",
        "[_Please refer to Vernacular Speech_._] ",
        "[_Please refer to Vernacular Speech_.]_:_ ",
        "[_Please refer to Vernacular Speech_.]: ",
    ],
)
def test_each_spelling_of_the_note_in_the_record_is_skipped(note: str) -> None:
    shared_text = "Mr Deputy Speaker, I have two points to raise."
    ordinal_to_transcript = {
        5: f"{note}{shared_text}",
    }

    assert _get_linked_ordinal(ordinal_to_transcript, 5, shared_text) == 5


def test_the_note_that_names_a_page_is_not_skipped() -> None:
    shared_text = "Mr Deputy Speaker, I have two points to raise."
    ordinal_to_transcript = {
        5: f"[_Please refer to Vernacular Speech_ on Pg 1026.] {shared_text}",
    }

    assert _get_linked_ordinal(ordinal_to_transcript, 5, shared_text) is None


def test_two_paragraphs_that_tie_after_the_note_link_to_the_nearer_then_the_lower() -> (
    None
):
    shared_text = "Mr Deputy Speaker, I have two points to raise."
    ordinal_to_transcript = {
        4: f"{_NOTE}{shared_text}",
        8: f"{_NOTE}{shared_text}",
        10: _OTHER_TRANSCRIPT,
    }

    assert _get_linked_ordinal(ordinal_to_transcript, 7, shared_text) == 8
    assert _get_linked_ordinal(ordinal_to_transcript, 6, shared_text) == 4


def test_a_paragraph_without_the_note_gives_no_anchor_after_the_note() -> None:
    assert get_ordinal_to_anchor_after_note({1: _OTHER_TRANSCRIPT}) == {}


def test_the_report_page_and_the_embed_find_the_paragraph_after_the_note() -> None:
    shared_text = "To improve road safety, the Government will further strengthen enforcement to prevent deregistered vehicles from being driven on public roads."
    revised_transcript = f"{_NOTE}{shared_text}"

    assert report_service._get_speech_link_data(
        {41: get_speech_anchor(revised_transcript)},
        get_ordinal_to_anchor_after_note({41: revised_transcript}),
        frozenset(),
        41,
        get_speech_anchor(shared_text),
    ) == SpeechLinkData(status=SpeechLinkStatus.FOUND, ordinal=41)


def test_an_anchor_leaves_out_an_asterisk_inside_a_word() -> None:
    assert get_speech_anchor("**A*STAR** funds research") == "astar funds research"


_SHORT_REPLY = "Yes, please."
_HEADING_TRANSCRIPT = "_Rehabilitation_"
_BUDGET_SITTING_DATE = date(2013, 3, 6)


# NOTE: before the two headings were stored these rows were numbered 1 to 3, so a link made then to the second "Yes, please." says 3
def _get_ordinal_to_row_with_headings() -> dict[int, tuple[str, SpeechKind]]:
    return {
        1: (_HEADING_TRANSCRIPT, SpeechKind.HEADING),
        2: (_SHORT_REPLY, SpeechKind.SPEECH),
        3: (_HEADING_TRANSCRIPT, SpeechKind.HEADING),
        4: (_OTHER_TRANSCRIPT, SpeechKind.SPEECH),
        5: (_SHORT_REPLY, SpeechKind.SPEECH),
    }


def _get_linked_ordinal_in_report(
    ordinal_to_row: dict[int, tuple[str, SpeechKind]],
    speech_ordinal: int,
    shared_text: str,
    report_type: ReportType = ReportType.BUDGET,
    sitting_date: date = _BUDGET_SITTING_DATE,
) -> Optional[int]:
    ordinal_to_transcript = {
        ordinal: transcript for ordinal, (transcript, _) in ordinal_to_row.items()
    }
    return get_linked_speech_ordinal(
        {
            ordinal: get_speech_anchor(transcript)
            for ordinal, transcript in ordinal_to_transcript.items()
        },
        get_ordinal_to_anchor_after_note(ordinal_to_transcript),
        get_uncounted_heading_ordinals(
            report_type,
            sitting_date,
            {ordinal: kind for ordinal, (_, kind) in ordinal_to_row.items()},
        ),
        speech_ordinal,
        get_speech_anchor(shared_text),
    )


@pytest.mark.parametrize(
    "sitting_date", [date(2013, 1, 1), _BUDGET_SITTING_DATE, date(2026, 3, 5)]
)
def test_a_budget_link_made_before_the_headings_counts_without_them(
    sitting_date: date,
) -> None:
    assert (
        _get_linked_ordinal_in_report(
            _get_ordinal_to_row_with_headings(),
            3,
            _SHORT_REPLY,
            sitting_date=sitting_date,
        )
        == 5
    )


def test_a_heading_after_the_number_moves_the_counted_place_too() -> None:
    ordinal_to_row = {
        1: (_HEADING_TRANSCRIPT, SpeechKind.HEADING),
        2: (_HEADING_TRANSCRIPT, SpeechKind.HEADING),
        3: (_OTHER_TRANSCRIPT, SpeechKind.SPEECH),
        4: (_OTHER_TRANSCRIPT, SpeechKind.SPEECH),
        5: (_SHORT_REPLY, SpeechKind.SPEECH),
        6: (_HEADING_TRANSCRIPT, SpeechKind.HEADING),
        7: (_SHORT_REPLY, SpeechKind.SPEECH),
    }

    assert _get_linked_ordinal_in_report(ordinal_to_row, 4, _SHORT_REPLY) == 7


@pytest.mark.parametrize("speech_ordinal", [2, 5])
def test_a_budget_link_made_after_the_headings_keeps_its_paragraph(
    speech_ordinal: int,
) -> None:
    assert (
        _get_linked_ordinal_in_report(
            _get_ordinal_to_row_with_headings(), speech_ordinal, _SHORT_REPLY
        )
        == speech_ordinal
    )


def test_a_later_link_whose_paragraph_moved_one_place_stays_near_its_number() -> None:
    ordinal_to_row = {
        ordinal: (_HEADING_TRANSCRIPT, SpeechKind.HEADING) for ordinal in range(1, 5)
    } | {ordinal: (_OTHER_TRANSCRIPT, SpeechKind.SPEECH) for ordinal in range(5, 13)}
    ordinal_to_row[7] = (_SHORT_REPLY, SpeechKind.SPEECH)
    ordinal_to_row[12] = (_SHORT_REPLY, SpeechKind.SPEECH)

    assert _get_linked_ordinal_in_report(ordinal_to_row, 6, _SHORT_REPLY) == 7


def test_a_tie_between_the_number_and_the_counted_place_takes_the_lower() -> None:
    ordinal_to_row = {
        1: (_HEADING_TRANSCRIPT, SpeechKind.HEADING),
        2: (_SHORT_REPLY, SpeechKind.SPEECH),
        3: (_HEADING_TRANSCRIPT, SpeechKind.HEADING),
        4: (_OTHER_TRANSCRIPT, SpeechKind.SPEECH),
        5: (_OTHER_TRANSCRIPT, SpeechKind.SPEECH),
        6: (_SHORT_REPLY, SpeechKind.SPEECH),
    }

    assert _get_linked_ordinal_in_report(ordinal_to_row, 3, _SHORT_REPLY) == 2


def test_the_paragraph_at_the_number_wins_over_the_one_at_the_counted_place() -> None:
    ordinal_to_row = {
        1: (_HEADING_TRANSCRIPT, SpeechKind.HEADING),
        2: (_SHORT_REPLY, SpeechKind.SPEECH),
        3: (_SHORT_REPLY, SpeechKind.SPEECH),
    }

    assert _get_linked_ordinal_in_report(ordinal_to_row, 2, _SHORT_REPLY) == 2


@pytest.mark.parametrize(
    ("report_type", "sitting_date"),
    [
        (ReportType.BUDGET, date(2012, 12, 31)),
        (ReportType.MOTION, _BUDGET_SITTING_DATE),
    ],
)
def test_another_report_looks_nearest_to_the_number(
    report_type: ReportType, sitting_date: date
) -> None:
    assert (
        _get_linked_ordinal_in_report(
            _get_ordinal_to_row_with_headings(),
            3,
            _SHORT_REPLY,
            report_type,
            sitting_date,
        )
        == 2
    )


def test_a_budget_report_with_no_headings_looks_nearest_to_the_number() -> None:
    ordinal_to_row = {
        2: (_SHORT_REPLY, SpeechKind.SPEECH),
        3: (_OTHER_TRANSCRIPT, SpeechKind.SPEECH),
        4: (_SHORT_REPLY, SpeechKind.SPEECH),
    }

    assert _get_linked_ordinal_in_report(ordinal_to_row, 3, _SHORT_REPLY) == 2


def test_the_counted_place_is_used_after_the_vernacular_note_too() -> None:
    ordinal_to_row = _get_ordinal_to_row_with_headings() | {
        2: (f"{_NOTE}{_SHORT_REPLY}", SpeechKind.SPEECH),
        5: (f"{_NOTE}{_SHORT_REPLY}", SpeechKind.SPEECH),
    }

    assert _get_linked_ordinal_in_report(ordinal_to_row, 3, _SHORT_REPLY) == 5


def test_words_in_no_paragraph_of_a_budget_report_link_nowhere() -> None:
    assert (
        _get_linked_ordinal_in_report(
            _get_ordinal_to_row_with_headings(), 3, "No such words."
        )
        is None
    )


@pytest.mark.parametrize(("speech_ordinal", "linked_ordinal"), [(0, 2), (99, 5)])
def test_a_number_outside_a_budget_report_links_to_the_nearest_paragraph(
    speech_ordinal: int, linked_ordinal: int
) -> None:
    assert (
        _get_linked_ordinal_in_report(
            _get_ordinal_to_row_with_headings(), speech_ordinal, _SHORT_REPLY
        )
        == linked_ordinal
    )


def _get_budget_report() -> Report:
    return Report(
        id=1,
        volume_number=90,
        parliament_number=12,
        sitting_date=datetime(2013, 3, 6),
        speech_number=1,
        title="Committee of Supply",
        report_id="budget-1#",
        report_type=ReportType.BUDGET,
        report_version="SPRS3",
    )


def _fake_report_speeches(service: object, monkeypatch: pytest.MonkeyPatch) -> None:
    speeches = [
        Speech(
            id=ordinal,
            ordinal=ordinal,
            transcript=transcript,
            kind=kind,
            sitting_date=datetime(2013, 3, 6),
            report_type=ReportType.BUDGET,
            report_id=1,
        )
        for ordinal, (transcript, kind) in _get_ordinal_to_row_with_headings().items()
    ]

    class _FakeSpeech:
        def __init__(self, session: Session):
            pass

        def get_all_by_report_id(self, report_id: int) -> list[Speech]:
            return speeches

    monkeypatch.setattr(service, "CRUDSpeech", _FakeSpeech)


def test_the_link_preview_counts_without_the_headings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _fake_report_speeches(preview_service, monkeypatch)

    preview = preview_service._get_speech_preview(
        _get_budget_report(), 3, get_speech_anchor(_SHORT_REPLY), MagicMock()
    )

    assert preview.path.endswith("?s=5&q=yes+please")


def test_the_report_page_counts_without_the_headings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    report = _get_budget_report()
    _fake_report_speeches(report_service, monkeypatch)
    pictures = MagicMock()
    pictures.return_value.get_all_by_report_id.return_value = []
    monkeypatch.setattr(report_service, "CRUDReportPicture", pictures)
    name_to_result = {
        "_get_validated_report": report,
        "get_membership_id_to_person": {},
        "_get_sitting_reports": [report],
        "_get_report_bill_data": None,
        "_get_report_asker_id_to_repeat_of": {},
        "_get_text_change_found_date": None,
        "_get_report_debate_reports_data": [],
        "_get_division_note_data": [],
        "_get_report_division_data": [],
        "_get_division_without_names_data": [],
        "_get_budget_financial_year": None,
    }
    for name, result in name_to_result.items():
        monkeypatch.setattr(report_service, name, MagicMock(return_value=result))

    get_report_response = report_service.get_report(
        "budget-1", 3, _SHORT_REPLY, MagicMock()
    )

    assert get_report_response.speech_link == SpeechLinkData(
        status=SpeechLinkStatus.MOVED, ordinal=5
    )
