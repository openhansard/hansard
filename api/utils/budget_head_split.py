import re
from typing import Optional

from enums import SpeechKind
from utils.budget_head_paragraph import BudgetHeadParagraph
from utils.markdown_text import strip_markdown

MAX_HEAD_ROW_LENGTH = 200
_HEAD_ROW = re.compile(r"Head\s+([A-Z]{1,2}|\d{1,4})\b", re.IGNORECASE)
_HEAD_STOOD_PART = re.compile(r"\bfor head\b.*\bordered to stand part\b", re.IGNORECASE)
# NOTE: a Development head is moved as "Head D44", with the D of the list before its number
_CUT_MOTION = re.compile(
    r"allocated for head (?:D(?=\d))?([A-Z]{1,2}|\d{1,4})\b", re.IGNORECASE
)


def _get_head_code_opened(
    paragraph: BudgetHeadParagraph,
    current_head_code: Optional[str],
    head_codes: set[str],
) -> Optional[str]:
    if (
        paragraph.kind == SpeechKind.SPEECH
        or len(paragraph.transcript) >= MAX_HEAD_ROW_LENGTH
    ):
        return None
    match = _HEAD_ROW.match(strip_markdown(paragraph.transcript))
    if match is None:
        return None
    head_code = match.group(1).upper()
    if head_code == current_head_code or head_code not in head_codes:
        return None
    return head_code


def _is_cut_moved_before_next_head_row(
    later_paragraphs: list[BudgetHeadParagraph],
    opened_head_code: str,
    current_head_code: Optional[str],
    head_codes: set[str],
) -> bool:
    cut_motion = re.compile(rf"allocated for head {opened_head_code}\b", re.IGNORECASE)
    for paragraph in later_paragraphs:
        if _get_head_code_opened(paragraph, current_head_code, head_codes) is not None:
            return False
        if paragraph.kind == SpeechKind.SPEECH and cut_motion.search(
            strip_markdown(paragraph.transcript)
        ):
            return True
    return False


def _get_head_code_of_first_cut(
    later_paragraphs: list[BudgetHeadParagraph],
) -> Optional[str]:
    for paragraph in later_paragraphs:
        if paragraph.kind != SpeechKind.SPEECH:
            continue
        match = _CUT_MOTION.search(strip_markdown(paragraph.transcript))
        if match is not None:
            return match.group(1).upper()
    return None


def _is_head_stood_part(paragraph: BudgetHeadParagraph) -> bool:
    return (
        paragraph.kind != SpeechKind.SPEECH
        and _HEAD_STOOD_PART.search(strip_markdown(paragraph.transcript)) is not None
    )


# NOTE: a stored report can run on into the next head's debate, as Finance's of 2011 runs into Education's. Either of two signs moves it on. A row opens another head and a cut is moved in speech for that head: it takes both, because a misprinted letter or a "Head I (cont.)" row would trip either alone, and amendments printed and then withdrawn move nothing, as in 1959. Or a head is ordered to stand part and the next cut moved in speech is for another head, as where 1962's Head 32 runs into 44 with no head row
def get_paragraphs_of_head(
    head_code: str,
    report_head_code: Optional[str],
    head_codes: set[str],
    report_paragraphs: list[BudgetHeadParagraph],
) -> list[BudgetHeadParagraph]:
    current_head_code = report_head_code
    head_paragraphs = []
    for place, paragraph in enumerate(report_paragraphs):
        opened_head_code = _get_head_code_opened(
            paragraph, current_head_code, head_codes
        )
        if opened_head_code is not None and _is_cut_moved_before_next_head_row(
            report_paragraphs[place + 1 :],
            opened_head_code,
            current_head_code,
            head_codes,
        ):
            current_head_code = opened_head_code
        if current_head_code == head_code:
            head_paragraphs.append(paragraph)
        if _is_head_stood_part(paragraph):
            moved_head_code = _get_head_code_of_first_cut(
                report_paragraphs[place + 1 :]
            )
            if moved_head_code in head_codes:
                current_head_code = moved_head_code
    return head_paragraphs
