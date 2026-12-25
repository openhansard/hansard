import pytest

from enums import SpeechKind
from utils.budget_head_paragraph import BudgetHeadParagraph
from utils.budget_head_split import get_paragraphs_of_head

_HEAD_CODES = {"I", "K", "M", "4", "33", "41"}


def _get_row(
    ordinal: int, transcript: str, kind: SpeechKind = SpeechKind.HEADING
) -> BudgetHeadParagraph:
    return BudgetHeadParagraph(1, ordinal, kind, "", "", transcript)


def _get_motion(ordinal: int, head_code: str) -> BudgetHeadParagraph:
    return _get_row(
        ordinal,
        f"That the total sum to be allocated for head {head_code} be reduced by $100.",
        SpeechKind.SPEECH,
    )


def _get_ordinals(
    head_code: str,
    paragraphs: list[BudgetHeadParagraph],
    report_head_code: str = "M",
) -> list[int]:
    return [
        paragraph.ordinal
        for paragraph in get_paragraphs_of_head(
            head_code, report_head_code, _HEAD_CODES, paragraphs
        )
    ]


def test_a_report_that_runs_on_gives_each_head_its_own_rows_and_switches_back() -> None:
    paragraphs = [
        _get_motion(1, "M"),
        _get_row(2, "_Head K – Ministry of Education_"),
        _get_motion(3, "K"),
        _get_row(4, "_Head K (cont.) –_"),
        _get_row(5, "_Head I – Ministry of Community Development_"),
        _get_motion(6, "I"),
        _get_row(7, "Head M -"),
        _get_motion(8, "M"),
    ]

    assert _get_ordinals("M", paragraphs) == [1, 7, 8]
    assert _get_ordinals("K", paragraphs) == [2, 3, 4]
    assert _get_ordinals("I", paragraphs) == [5, 6]


def test_an_unclassified_row_opens_a_head_too() -> None:
    paragraphs = [
        _get_motion(1, "33"),
        _get_row(2, "Head 41", SpeechKind.UNCLASSIFIED),
        _get_motion(3, "41"),
    ]

    assert _get_ordinals("33", paragraphs, "33") == [1]
    assert _get_ordinals("41", paragraphs, "33") == [2, 3]


def test_a_cut_for_a_longer_number_does_not_open_a_head() -> None:
    paragraphs = [
        _get_motion(1, "33"),
        _get_row(2, "Head 4 -"),
        _get_motion(3, "41"),
    ]

    assert _get_ordinals("33", paragraphs, "33") == [1, 2, 3]


@pytest.mark.parametrize(
    "paragraphs",
    [
        [_get_row(1, "Head K (cont.)")],
        [_get_motion(1, "K"), _get_row(2, "Head K -")],
        [_get_row(1, "Head K -"), _get_row(2, "Head I -"), _get_motion(3, "K")],
        [_get_motion(1, "K")],
        [_get_row(1, "Head Z -"), _get_motion(2, "Z")],
        [
            _get_row(1, "Head K was the subject.", SpeechKind.SPEECH),
            _get_motion(2, "K"),
        ],
        [_get_row(1, "Head K " + "x" * 200), _get_motion(2, "K")],
    ],
)
def test_it_takes_both_a_head_row_and_a_cut_for_that_head(
    paragraphs: list[BudgetHeadParagraph],
) -> None:
    assert _get_ordinals("M", paragraphs) == [
        paragraph.ordinal for paragraph in paragraphs
    ]


# NOTE: the shape of 1959, Head 49: amendments to Heads 50 and 54 are printed under their own head rows and withdrawn, so no one moves them
def test_printed_amendments_that_are_withdrawn_do_not_make_a_report_run_on() -> None:
    paragraphs = [
        _get_row(1, "Head 49-"),
        _get_row(2, "* Head 50-"),
        _get_row(
            3,
            "That the sum to be allocated for Head 50 be reduced by $10.",
            SpeechKind.DOCUMENT_TEXT,
        ),
        _get_row(4, "+ Head 54-", SpeechKind.UNCLASSIFIED),
        _get_row(
            5,
            "That the sum to be allocated for Head 54 be reduced by $10.",
            SpeechKind.DOCUMENT_TEXT,
        ),
        _get_row(6, "Yes, Sir.", SpeechKind.SPEECH),
        _get_row(7, "Question put, and agreed to.", SpeechKind.PROCEDURAL),
    ]
    head_codes = {"49", "50", "54"}

    assert get_paragraphs_of_head("49", "49", head_codes, paragraphs) == paragraphs
    assert get_paragraphs_of_head("50", "49", head_codes, paragraphs) == []
    assert get_paragraphs_of_head("54", "49", head_codes, paragraphs) == []


def _get_stood_part(
    ordinal: int, kind: SpeechKind = SpeechKind.PROCEDURAL
) -> BudgetHeadParagraph:
    return _get_row(
        ordinal, "The sum of $10 for Head M ordered to stand part.", kind=kind
    )


# NOTE: the shape of 1962, Head 32: its report goes on to Head 44 with no head row, and moves its cut as "Head D44"
@pytest.mark.parametrize("moved_as", ["K", "D41"])
def test_a_cut_after_a_head_stands_part_opens_a_head_with_no_head_row(
    moved_as: str,
) -> None:
    paragraphs = [
        _get_motion(1, "M"),
        _get_stood_part(2),
        _get_row(3, "The following amendment stood in the name of Mr Tan -"),
        _get_motion(4, moved_as),
    ]

    assert _get_ordinals("M", paragraphs) == [1, 2]
    assert _get_ordinals(moved_as.removeprefix("D"), paragraphs) == [3, 4]


@pytest.mark.parametrize(
    "paragraphs",
    [
        [_get_stood_part(1), _get_motion(2, "M"), _get_motion(3, "K")],
        [_get_stood_part(1), _get_motion(2, "Z")],
        [_get_stood_part(1, SpeechKind.SPEECH), _get_motion(2, "K")],
        [
            _get_stood_part(1),
            _get_row(
                2,
                "That the sum to be allocated for Head K be reduced by $10.",
                SpeechKind.DOCUMENT_TEXT,
            ),
        ],
    ],
)
def test_a_head_that_stands_part_moves_nothing_without_a_cut_for_another_head(
    paragraphs: list[BudgetHeadParagraph],
) -> None:
    assert _get_ordinals("M", paragraphs) == [
        paragraph.ordinal for paragraph in paragraphs
    ]
