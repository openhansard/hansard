from typing import Optional

from database.division import Division
from schemas.division import DivisionQuestionData
from settings import settings


def get_division_question_data(division: Division) -> Optional[DivisionQuestionData]:
    if not settings.is_division_question_enabled or division.question_text is None:
        return None
    return DivisionQuestionData(
        text=division.question_text,
        source=division.question_source,
        referred_text=division.question_referred_text,
    )
