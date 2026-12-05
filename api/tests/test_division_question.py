from datetime import date
from typing import Optional

import pytest

from database.division import Division
from enums import DivisionCountSource, DivisionListStatus, DivisionQuestionSource
from middleware.division_question import get_division_question_data
from settings import settings

_GATE_SETTING_NAME = "is_division_question_enabled"
_QUESTION_TEXT = 'Question put, "That the Bill be now read a Second time."'
_REFERRED_TEXT = "That this Parliament:\nnotes the motion."


def _get_division(
    question_text: Optional[str],
    question_source: DivisionQuestionSource,
    question_referred_text: Optional[str],
) -> Division:
    return Division(
        id=1,
        sitting_date=date(2025, 2, 4),
        parliament_number=15,
        count_source=DivisionCountSource.PRINTED_LINE,
        printed_counts="Ayes, 2",
        list_status=DivisionListStatus.STORED,
        question_text=question_text,
        question_source=question_source,
        question_referred_text=question_referred_text,
    )


def test_a_stored_question_is_null_while_the_setting_is_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, False)
    division = _get_division(
        _QUESTION_TEXT, DivisionQuestionSource.PUT_LINE, _REFERRED_TEXT
    )

    assert get_division_question_data(division) is None


def test_a_stored_question_goes_out_as_stored_while_the_setting_is_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, True)
    division = _get_division(
        _QUESTION_TEXT, DivisionQuestionSource.PUT_LINE, _REFERRED_TEXT
    )

    question = get_division_question_data(division)

    assert question is not None
    assert question.text == _QUESTION_TEXT
    assert question.source == DivisionQuestionSource.PUT_LINE
    assert question.referred_text == _REFERRED_TEXT


def test_a_division_with_no_question_read_is_null_while_the_setting_is_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, _GATE_SETTING_NAME, True)
    division = _get_division(None, DivisionQuestionSource.NOT_READ, None)

    assert get_division_question_data(division) is None
