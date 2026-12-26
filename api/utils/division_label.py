import re
from typing import Optional

SECOND_READING_LABEL = "Second reading"
THIRD_READING_LABEL = "Third reading"
_ADJOURNMENT_LABEL = "Adjournment"
_NEW_CLAUSE_LABEL = "New clause"
_AMENDMENT_LABEL = "Amendment"
_MOTION_LABEL = "Motion"
_UNNAMED_VOTE_LABEL = "Vote"

# NOTE: "the Bill", because a vote that a clause be read a second time is not the Bill's second reading
_SECOND_READING_QUESTION = re.compile(
    r"the bill(, as amended,)? be (now )?read (a|the) second time", re.IGNORECASE
)
_THIRD_READING_QUESTION = re.compile(
    r"the bill(, as amended,)? be (now )?read (a|the) third time", re.IGNORECASE
)
_ADJOURNMENT_QUESTION = re.compile(
    r"that the debate (be )?now adjourned", re.IGNORECASE
)
_NEW_CLAUSE_QUESTION = re.compile(
    r"that the clause be read a second time", re.IGNORECASE
)
_CLAUSE_QUESTION = re.compile(r"that clause (\d+\w*)", re.IGNORECASE)
_HEAD_QUESTION = re.compile(r"head ([\w.]+)\b.*reduced by", re.IGNORECASE)
_AMENDMENT_QUESTION = re.compile(
    r"(words?|figures?|clause)\b.{0,90}(left out|inserted|added)|on the amendment|that the amendment",
    re.IGNORECASE,
)
_MOTION_QUESTION = re.compile(
    r"(original|main) (question|motion)|question is the motion|motion as moved|that (on )?(this|the) (house|parliament|assembly)|that parliament|the motion standing",
    re.IGNORECASE,
)

# NOTE: the paragraphs that can print what a vote decided, matched by Postgres and by Python alike; "Adjourned accordingly" is the House rising for the day, not the vote's result
DIVISION_RESULT_LINE_PATTERN = r"^\W*(?!adjourned|sitting|order).{0,160}(accordingly|agreed to|negatived|read (a|the) (second|third) time)"
_SECOND_READING_RESULT = re.compile(
    r"^\W*bill\b.*read (a|the) second time", re.IGNORECASE
)
_THIRD_READING_RESULT = re.compile(
    r"^\W*bill\b.*read (a|the) third time", re.IGNORECASE
)
_AMENDMENT_RESULT = re.compile(r"^\W*(question on the )?am\w*ndments?\b", re.IGNORECASE)
_MOTION_RESULT = re.compile(
    r"^\W*((original |main )?motion|(original|main) question)\b", re.IGNORECASE
)


def _get_label_of_question(printed_question_text: str) -> Optional[str]:
    question_text = " ".join(printed_question_text.split())
    if _SECOND_READING_QUESTION.search(question_text) is not None:
        return SECOND_READING_LABEL
    if _THIRD_READING_QUESTION.search(question_text) is not None:
        return THIRD_READING_LABEL
    if _ADJOURNMENT_QUESTION.search(question_text) is not None:
        return _ADJOURNMENT_LABEL
    if _NEW_CLAUSE_QUESTION.search(question_text) is not None:
        return _NEW_CLAUSE_LABEL
    clause = _CLAUSE_QUESTION.search(question_text)
    if clause is not None:
        return f"Clause {clause.group(1).upper()}"
    head = _HEAD_QUESTION.search(question_text)
    if head is not None:
        return f"Amendment to Head {head.group(1)}"
    if _AMENDMENT_QUESTION.search(question_text) is not None:
        return _AMENDMENT_LABEL
    if _MOTION_QUESTION.search(question_text) is not None:
        return _MOTION_LABEL
    return None


def _get_label_of_result_line(result_line: str) -> str:
    if _SECOND_READING_RESULT.search(result_line) is not None:
        return SECOND_READING_LABEL
    if _THIRD_READING_RESULT.search(result_line) is not None:
        return THIRD_READING_LABEL
    if _AMENDMENT_RESULT.search(result_line) is not None:
        return _AMENDMENT_LABEL
    if _MOTION_RESULT.search(result_line) is not None:
        return _MOTION_LABEL
    return _UNNAMED_VOTE_LABEL


def is_division_named_by_question(question_text: Optional[str]) -> bool:
    return (
        question_text is not None and _get_label_of_question(question_text) is not None
    )


def get_division_label(question_text: Optional[str], result_line: Optional[str]) -> str:
    question_label = (
        None if question_text is None else _get_label_of_question(question_text)
    )
    if question_label is not None:
        return question_label
    if result_line is None:
        return _UNNAMED_VOTE_LABEL
    return _get_label_of_result_line(result_line)
