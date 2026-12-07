from datetime import datetime
from typing import Optional
from unittest.mock import MagicMock

import pytest
from sqlmodel import Session

from database.report import Report
from database.speech import Speech
from enums import ReportType
from services import preview as preview_service

_REPORT_ID = 1
_SITTING_DATE = datetime(2026, 10, 6)
_SITTING_DATE_LABEL = "6 October 2026"
_LEADER_LABEL = "The Leader of the House (Ms Indranee Rajah)"
_MOTION = 'Mr Speaker, I move, "That Parliament do now adjourn."'
_LEADER_CORRECTION = "And just one correction. It should have been Elizabeth Barrack Browning and not Robert Barrack Browning."
_QUESTION_PROPOSED = "Question proposed."
_CHAIR_LABEL = "Mr Speaker"
_CHAIR_CALL = "Assoc Prof Jamus Lim."
_MEMBER_LABEL = "Assoc Prof Jamus Jerome Lim (Sengkang)"
_MEMBER_OPENING = "Many, if not most, of us think of local food as a defining part of our national identity and one of the things we crave most when we venture abroad."
_MINISTER_LABEL = "Dr Vivian Balakrishnan"
_MINISTER_REPLY = "Deputy Speaker, Sir, I thank the hon Member for a quintessential Lee Bee Wah speech, brutally frank, but straight from the heart."
_MINISTER_SECOND_PARAGRAPH = (
    "Let us start with the first point. A clean and green Singapore."
)


class _FakeCRUDSpeech:
    speeches: tuple[Speech, ...] = ()

    def __init__(self, session: Session):
        pass

    def get_all_by_report_id(self, report_id: int) -> list[Speech]:
        return list(_FakeCRUDSpeech.speeches)

    def get_first_by_report_id(self, report_id: int) -> Optional[Speech]:
        return _FakeCRUDSpeech.speeches[0]


def _get_speech(ordinal: int, speaker: Optional[str], transcript: str) -> Speech:
    return Speech(
        id=ordinal,
        ordinal=ordinal,
        speaker=speaker,
        transcript=transcript,
        sitting_date=_SITTING_DATE,
        report_type=ReportType.ADJOURNMENT_MATTER,
    )


def _get_description(
    speeches: tuple[Speech, ...], monkeypatch: pytest.MonkeyPatch
) -> str:
    _FakeCRUDSpeech.speeches = speeches
    monkeypatch.setattr(preview_service, "CRUDSpeech", _FakeCRUDSpeech)
    return preview_service._get_report_preview_description(
        Report(id=_REPORT_ID, report_type=ReportType.ADJOURNMENT_MATTER),  # type: ignore[call-arg]
        _SITTING_DATE_LABEL,
        [],
        MagicMock(),
    )


def test_an_adjournment_matter_preview_quotes_the_member_who_raised_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    speeches = (
        _get_speech(1, _LEADER_LABEL, _MOTION),
        _get_speech(2, None, _QUESTION_PROPOSED),
        _get_speech(3, _CHAIR_LABEL, _CHAIR_CALL),
        _get_speech(4, _MEMBER_LABEL, _MEMBER_OPENING),
    )

    description = _get_description(speeches, monkeypatch)

    assert description == f"{_MEMBER_LABEL}: {_MEMBER_OPENING}"


def test_an_adjournment_matter_preview_skips_a_second_paragraph_by_the_mover(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    speeches = (
        _get_speech(1, _LEADER_LABEL, _MOTION),
        _get_speech(2, _LEADER_LABEL, _LEADER_CORRECTION),
        _get_speech(3, None, _QUESTION_PROPOSED),
        _get_speech(4, _MEMBER_LABEL, _MEMBER_OPENING),
    )

    description = _get_description(speeches, monkeypatch)

    assert description == f"{_MEMBER_LABEL}: {_MEMBER_OPENING}"


def test_an_adjournment_matter_that_opens_without_the_motion_keeps_its_first_paragraph(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    speeches = (
        _get_speech(1, _MINISTER_LABEL, _MINISTER_REPLY),
        _get_speech(2, _MINISTER_LABEL, _MINISTER_SECOND_PARAGRAPH),
    )

    description = _get_description(speeches, monkeypatch)

    assert description == f"{_MINISTER_LABEL}: {_MINISTER_REPLY}"
