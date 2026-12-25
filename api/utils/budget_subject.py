import re
from dataclasses import dataclass
from typing import Optional, Union

from enums import SpeechKind
from utils.budget_head_paragraph import BudgetHeadParagraph
from utils.markdown_text import strip_markdown
from utils.speaker_label import is_chair_speaker_label

# NOTE: before FY2004 a heading row is a "Head 32 -" line or a sub-heading inside one speech, not a subject a Member raised
_FIRST_FINANCIAL_YEAR_WITH_SUBJECTS = 2004
_PROCEDURAL_HEADING = re.compile(
    r"^[\W_]*(?:head\b|sitting resum|sitting suspended|amendment, by leave)",
    re.IGNORECASE,
)
# NOTE: "An hon. Member" and "Some Members" name nobody
_NAMELESS_LABEL = re.compile(r"\bMembers?$", re.IGNORECASE)
_FULL_MINISTER_LABEL = re.compile(
    r"^The (?:(?:Acting|First|Second|Senior|Deputy Prime|Prime|Coordinating) )*Minister\b(?! of State)"
)


@dataclass(frozen=True, slots=True)
class BudgetSubject:
    title: str
    heading: BudgetHeadParagraph


def _is_raiser(paragraph: BudgetHeadParagraph) -> bool:
    return (
        paragraph.kind == SpeechKind.SPEECH
        and paragraph.speaker_label != ""
        and not is_chair_speaker_label(paragraph.speaker_label)
    )


def _is_already_speaking(
    paragraph: BudgetHeadParagraph, previous_speech: Optional[BudgetHeadParagraph]
) -> bool:
    return (
        previous_speech is not None
        and previous_speech.report_id == paragraph.report_id
        and previous_speech.speaker_key == paragraph.speaker_key
    )


# NOTE: the paragraphs come in the record's order. Members stack two or three headings over one speech, so every heading still waiting goes to the next Member who speaks in its report. A full Minister's headings are parts of a reply. So are a junior office holder's when they were already speaking at their first heading, though this leaves out about 10 subjects they did raise
def get_speaker_key_to_subjects(
    financial_year: int,
    paragraphs: list[BudgetHeadParagraph],
    office_holder_keys: set[Union[int, str]],
) -> dict[Union[int, str], list[BudgetSubject]]:
    if financial_year < _FIRST_FINANCIAL_YEAR_WITH_SUBJECTS:
        return {}
    replying_keys = {
        paragraph.speaker_key
        for paragraph in paragraphs
        if _is_raiser(paragraph)
        and _FULL_MINISTER_LABEL.search(paragraph.speaker_label) is not None
    }
    speaker_key_to_title_to_subject: dict[
        Union[int, str], dict[str, BudgetSubject]
    ] = {}
    waiting_subjects: list[BudgetSubject] = []
    previous_speech: Optional[BudgetHeadParagraph] = None
    for paragraph in paragraphs:
        if paragraph.kind == SpeechKind.HEADING:
            title = strip_markdown(paragraph.transcript)
            if _PROCEDURAL_HEADING.search(title) is None:
                waiting_subjects.append(BudgetSubject(title, paragraph))
            continue
        if not _is_raiser(paragraph):
            continue
        subjects = [
            subject
            for subject in waiting_subjects
            if subject.heading.report_id == paragraph.report_id
        ]
        waiting_subjects = []
        speaker_key = paragraph.speaker_key
        if (
            subjects
            and speaker_key in office_holder_keys
            and speaker_key not in speaker_key_to_title_to_subject
            and _is_already_speaking(paragraph, previous_speech)
        ):
            replying_keys.add(speaker_key)
        previous_speech = paragraph
        if speaker_key in replying_keys:
            continue
        for subject in subjects:
            speaker_key_to_title_to_subject.setdefault(speaker_key, {}).setdefault(
                subject.title.casefold(), subject
            )
    return {
        speaker_key: list(title_to_subject.values())
        for speaker_key, title_to_subject in speaker_key_to_title_to_subject.items()
    }


def get_member_speaker_keys(
    paragraphs: list[BudgetHeadParagraph],
    office_holder_keys: set[Union[int, str]],
) -> list[Union[int, str]]:
    return list(
        dict.fromkeys(
            paragraph.speaker_key
            for paragraph in paragraphs
            if _is_raiser(paragraph)
            and paragraph.speaker_key not in office_holder_keys
            and _NAMELESS_LABEL.search(paragraph.speaker_label) is None
        )
    )
