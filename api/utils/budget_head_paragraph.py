from dataclasses import dataclass
from typing import Optional, Union

from enums import SpeechKind


# NOTE: a speaker key is the person id, or the printed label where the archive links no person
@dataclass(frozen=True, slots=True)
class BudgetHeadParagraph:
    report_id: int
    ordinal: int
    kind: Optional[SpeechKind]
    speaker_label: str
    speaker_key: Union[int, str]
    transcript: str
