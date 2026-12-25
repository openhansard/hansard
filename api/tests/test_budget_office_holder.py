import pytest

from enums import SpeechKind
from utils.budget_head_paragraph import BudgetHeadParagraph
from utils.budget_office_holder import get_speaker_key_to_office_printed


def _get_speech(speaker_label: str, speaker_key: int = 7) -> BudgetHeadParagraph:
    return BudgetHeadParagraph(
        1, 1, SpeechKind.SPEECH, speaker_label, speaker_key, "words"
    )


@pytest.mark.parametrize(
    ("speaker_label", "office_printed"),
    [
        (
            "The Minister for Education (Mr Desmond Lee)",
            "Minister for Education",
        ),
        (
            "The Minister for Education (Schools) (Mr Ng Chee Meng)",
            "Minister for Education (Schools)",
        ),
        (
            "The Minister of State for Education (RAdm (NS) Lui Tuck Yew)",
            "Minister of State for Education",
        ),
        (
            "The Senior Minister of State for Finance (Mrs Lim Hwee Hua) (for the Minister for Finance)",
            "Senior Minister of State for Finance (for the Minister for Finance)",
        ),
        ("The Prime Minister", "Prime Minister"),
        (
            "Dr Goh Keng Swee (for the Prime Minister)",
            "for the Prime Minister",
        ),
    ],
)
def test_the_office_is_the_label_without_the_name(
    speaker_label: str, office_printed: str
) -> None:
    assert get_speaker_key_to_office_printed([_get_speech(speaker_label)]) == {
        7: office_printed
    }


@pytest.mark.parametrize(
    "speaker_label",
    [
        "Mr Desmond Lee",
        "Mr Speaker",
        "The Chairman",
        "The Deputy Speaker (Mr Charles Chong)",
        "The temporary Chairman (Mr Lim Cheng Lock)",
        "The Leader of the Opposition (Mr Pritam Singh)",
    ],
)
def test_a_member_the_chair_and_the_opposition_leader_do_not_answer(
    speaker_label: str,
) -> None:
    assert get_speaker_key_to_office_printed([_get_speech(speaker_label)]) == {}


def test_a_speakers_first_office_label_is_kept() -> None:
    paragraphs = [
        _get_speech("Mr Chan", 7),
        _get_speech("The Minister for Health (Mr Chan)", 7),
        _get_speech("The Prime Minister", 8),
        _get_speech("The Minister for Defence (Mr Chan)", 7),
    ]

    assert list(get_speaker_key_to_office_printed(paragraphs).items()) == [
        (7, "Minister for Health"),
        (8, "Prime Minister"),
    ]


def test_a_row_that_is_not_speech_names_no_office_holder() -> None:
    paragraph = BudgetHeadParagraph(
        1, 1, SpeechKind.PROCEDURAL, "The Prime Minister", 7, "words"
    )

    assert get_speaker_key_to_office_printed([paragraph]) == {}
