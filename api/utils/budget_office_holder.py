import re
from typing import Union

from enums import SpeechKind
from utils.budget_head_paragraph import BudgetHeadParagraph
from utils.speaker_label import is_chair_speaker_label

# NOTE: the office rule of app/src/lib/whoSpoke.ts: a label opens with the office, or names the office the Member answers for
_OFFICE_LABEL = re.compile(r"^The |\(for ")
_OFFICE_ARTICLE = "The "
_LEADER_OF_THE_OPPOSITION_LABEL_PREFIX = "The Leader of the Opposition"
_FOR_BRACKET = re.compile(r"\((for (?:[^()]|\([^()]*\))*)\)")
# NOTE: a name in brackets opens with a title, so the brackets of an office, such as (Schools), stay
_NAME_BRACKET = re.compile(
    r"\s*\((?:Mr|Mrs|Ms|Mdm|Dr|Miss|Assoc|Prof|Er|BG|RAdm|Cdre|Col|Maj|Encik|Inche|Haji|Dato|Tun|Tuan)\b(?:[^()]|\([^()]*\))*\)"
)


def _is_office_label(speaker_label: str) -> bool:
    return (
        _OFFICE_LABEL.search(speaker_label) is not None
        and not is_chair_speaker_label(speaker_label)
        and not speaker_label.startswith(_LEADER_OF_THE_OPPOSITION_LABEL_PREFIX)
    )


def _get_office_printed(speaker_label: str) -> str:
    if speaker_label.startswith(_OFFICE_ARTICLE):
        return _NAME_BRACKET.sub(
            "", speaker_label.removeprefix(_OFFICE_ARTICLE)
        ).strip()
    for_match = _FOR_BRACKET.search(speaker_label)
    if for_match is None:
        return speaker_label
    return for_match.group(1)


def get_speaker_key_to_office_printed(
    paragraphs: list[BudgetHeadParagraph],
) -> dict[Union[int, str], str]:
    speaker_key_to_office_printed: dict[Union[int, str], str] = {}
    for paragraph in paragraphs:
        if paragraph.kind == SpeechKind.SPEECH and _is_office_label(
            paragraph.speaker_label
        ):
            speaker_key_to_office_printed.setdefault(
                paragraph.speaker_key, _get_office_printed(paragraph.speaker_label)
            )
    return speaker_key_to_office_printed
