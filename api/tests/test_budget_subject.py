from typing import Optional, Union

import pytest

from enums import SpeechKind
from utils.budget_head_paragraph import BudgetHeadParagraph
from utils.budget_subject import get_speaker_key_to_subjects

_YEAR = 2026


def _get_heading(ordinal: int, title: str, report_id: int = 1) -> BudgetHeadParagraph:
    return BudgetHeadParagraph(
        report_id, ordinal, SpeechKind.HEADING, "", "", f"_{title}_"
    )


def _get_speech(
    ordinal: int,
    speaker_key: Union[int, str],
    speaker_label: str = "Mr Tan",
    report_id: int = 1,
) -> BudgetHeadParagraph:
    return BudgetHeadParagraph(
        report_id, ordinal, SpeechKind.SPEECH, speaker_label, speaker_key, "words"
    )


def _get_speaker_key_to_titles(
    paragraphs: list[BudgetHeadParagraph],
    office_holder_keys: Optional[set[Union[int, str]]] = None,
    financial_year: int = _YEAR,
) -> dict[Union[int, str], list[str]]:
    return {
        speaker_key: [subject.title for subject in subjects]
        for speaker_key, subjects in get_speaker_key_to_subjects(
            financial_year, paragraphs, office_holder_keys or set()
        ).items()
    }


def test_stacked_headings_all_go_to_the_next_member() -> None:
    paragraphs = [
        _get_heading(1, "Healthcare costs"),
        _get_heading(2, "Ageing"),
        _get_heading(3, "Mental health"),
        _get_speech(4, 7),
    ]

    assert _get_speaker_key_to_titles(paragraphs) == {
        7: ["Healthcare costs", "Ageing", "Mental health"]
    }


@pytest.mark.parametrize(
    "speaker_label",
    [
        "The Minister for Law",
        "The Acting Second Minister for Finance",
        "The Senior Minister",
        "The First Deputy Prime Minister",
        "The Coordinating Minister for Public Services",
    ],
)
def test_a_full_ministers_headings_are_dropped(speaker_label: str) -> None:
    paragraphs = [
        _get_heading(1, "Ageing"),
        _get_speech(2, 7),
        _get_heading(3, "Courts"),
        _get_speech(4, 9, speaker_label),
    ]

    assert _get_speaker_key_to_titles(paragraphs, {9}) == {7: ["Ageing"]}


@pytest.mark.parametrize(
    "speaker_label",
    [
        "The Minister of State for Trade and Industry",
        "The Senior Minister of State for Law",
        "The Senior Parliamentary Secretary to the Minister for Manpower",
    ],
)
def test_a_junior_office_holder_who_comes_to_a_subject_keeps_every_heading(
    speaker_label: str,
) -> None:
    paragraphs = [
        _get_heading(1, "Ageing"),
        _get_speech(2, 7),
        _get_heading(3, "Exports"),
        _get_speech(4, 9, speaker_label),
        _get_heading(5, "Tourism"),
        _get_speech(6, 9, speaker_label),
    ]

    assert _get_speaker_key_to_titles(paragraphs, {9}) == {
        7: ["Ageing"],
        9: ["Exports", "Tourism"],
    }


def test_a_junior_office_holder_already_speaking_keeps_no_heading() -> None:
    label = "The Minister of State for Law"
    paragraphs = [
        _get_speech(1, 9, label),
        _get_speech(2, 3, "The Chairman"),
        _get_heading(3, "Our reply"),
        _get_speech(4, 9, label),
        _get_speech(5, 7),
        _get_heading(6, "Legal aid"),
        _get_speech(7, 9, label),
    ]

    assert _get_speaker_key_to_titles(paragraphs, {9}) == {}


def test_a_member_already_speaking_keeps_their_heading() -> None:
    paragraphs = [
        _get_speech(1, 7),
        _get_heading(2, "Legal aid"),
        _get_speech(3, 7),
    ]

    assert _get_speaker_key_to_titles(paragraphs) == {7: ["Legal aid"]}


def test_a_speech_in_another_report_does_not_count_as_already_speaking() -> None:
    label = "The Minister of State for Law"
    paragraphs = [
        _get_speech(1, 9, label),
        _get_heading(1, "Legal aid", report_id=2),
        _get_speech(2, 9, label, report_id=2),
    ]

    assert _get_speaker_key_to_titles(paragraphs, {9}) == {9: ["Legal aid"]}


def test_a_procedural_row_is_not_a_subject() -> None:
    paragraphs = [
        _get_heading(1, "Head V (cont)"),
        _get_heading(2, "Sitting resumed at 2.30 pm"),
        _get_heading(3, "Sitting suspended"),
        _get_heading(4, "Amendment, by leave, withdrawn"),
        _get_heading(5, "Head T (cont.) – "),
        _get_heading(6, "Headcount"),
        _get_speech(7, 7),
    ]

    assert _get_speaker_key_to_titles(paragraphs) == {7: ["Headcount"]}


def test_the_chair_is_looked_past() -> None:
    paragraphs = [
        _get_heading(1, "Ageing"),
        _get_speech(2, 3, "The Chairman"),
        _get_speech(3, 4, "Mr Deputy Speaker"),
        _get_speech(4, 5, "The temporary Chairman (Mr Lim)"),
        _get_speech(5, "", ""),
        _get_speech(6, 7),
    ]

    assert _get_speaker_key_to_titles(paragraphs) == {7: ["Ageing"]}


def test_a_heading_does_not_cross_into_the_next_report() -> None:
    paragraphs = [
        _get_heading(1, "Ageing"),
        _get_speech(1, 7, report_id=2),
    ]

    assert _get_speaker_key_to_titles(paragraphs) == {}


def test_a_members_repeated_words_are_kept_once_and_two_members_each_keep_them() -> (
    None
):
    paragraphs = [
        _get_heading(1, "Ageing"),
        _get_speech(2, 7),
        _get_heading(3, "Jobs"),
        _get_speech(4, 8),
        _get_heading(5, "ageing"),
        _get_speech(6, 7),
        _get_heading(7, "Ageing"),
        _get_speech(8, 8),
    ]

    speaker_key_to_subjects = get_speaker_key_to_subjects(_YEAR, paragraphs, set())

    assert {
        speaker_key: [(subject.title, subject.heading.ordinal) for subject in subjects]
        for speaker_key, subjects in speaker_key_to_subjects.items()
    } == {7: [("Ageing", 1)], 8: [("Jobs", 3), ("Ageing", 7)]}


def test_no_subjects_before_financial_year_2004() -> None:
    paragraphs = [_get_heading(1, "Ageing"), _get_speech(2, 7)]

    assert _get_speaker_key_to_titles(paragraphs, financial_year=2003) == {}
    assert _get_speaker_key_to_titles(paragraphs, financial_year=2004) == {
        7: ["Ageing"]
    }
