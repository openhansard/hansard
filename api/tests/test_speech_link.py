from typing import Optional

import pytest

from enums import SpeechLinkStatus
from schemas.report import SpeechLinkData
from services import report as report_service
from utils.speech_link import (
    get_linked_speech_ordinal,
    get_ordinal_to_anchor_after_note,
    get_speech_anchor,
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
        41,
        get_speech_anchor(shared_text),
    ) == SpeechLinkData(status=SpeechLinkStatus.FOUND, ordinal=41)


def test_an_anchor_leaves_out_an_asterisk_inside_a_word() -> None:
    assert get_speech_anchor("**A*STAR** funds research") == "astar funds research"
