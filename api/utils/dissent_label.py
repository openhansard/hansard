import re
from typing import Optional

from enums import DissentDecision
from utils.division_label import (
    AMENDMENT_LABEL,
    MOTION_LABEL,
    NEW_CLAUSE_LABEL,
    SECOND_READING_LABEL,
    THIRD_READING_LABEL,
    UNNAMED_VOTE_LABEL,
    get_division_label,
    get_question_label,
)

_CLAUSE_LABEL = "Clause "
_CLAUSES_LABEL = "Clauses "
_SECOND_AND_THIRD_READINGS_LABEL = "Second and third readings"
_LABEL_TO_PLURAL_LABEL = {
    AMENDMENT_LABEL: "Amendments",
    NEW_CLAUSE_LABEL: "New clauses",
    MOTION_LABEL: "Motions",
    UNNAMED_VOTE_LABEL: "Votes",
}

_CLAUSES_QUESTION = re.compile(
    r"\bclauses? (?P<first>\d+\w*)(?: to (?P<last>\d+\w*))?(?: inclusive)? (?:agreed to|negatived|(?:ordered to )?stand part)",
    re.IGNORECASE,
)
_NEW_CLAUSE_QUESTION = re.compile(r"\bnew clause\b", re.IGNORECASE)
_AMENDMENT_QUESTION = re.compile(
    r"\bamendment n(?:umber|o)\b|\bin line \d+", re.IGNORECASE
)
_QUOTED_TEXT_PATTERN = re.compile(r"[\"“].*[\"”]", re.DOTALL)
_NEGATIVED_PATTERN = re.compile(r"\bnegatived\b", re.IGNORECASE)
_AGREED_PATTERN = re.compile(
    r"\bagreed to\b|\bread a (?:second|third) time\b|\bstand part\b|^\W*resolved\b",
    re.IGNORECASE,
)

# NOTE: the procedural lines that can print what the House decided after the names, matched by Postgres and by Python alike
DISSENT_RESULT_LINE_PATTERN = r"^\W*(resolved|.{0,160}(agreed to|negatived|read a (second|third) time|ordered to stand part))"


def _get_label_of_text(printed_text: str) -> Optional[str]:
    text = " ".join(printed_text.split())
    clauses = _CLAUSES_QUESTION.search(text)
    if clauses is not None and clauses.group("last") is not None:
        return f"{_CLAUSES_LABEL}{clauses.group('first')} to {clauses.group('last')}"
    if clauses is not None:
        return f"{_CLAUSE_LABEL}{clauses.group('first')}"
    if _NEW_CLAUSE_QUESTION.search(text) is not None:
        return NEW_CLAUSE_LABEL
    if _AMENDMENT_QUESTION.search(text) is not None:
        return AMENDMENT_LABEL
    return get_question_label(text)


def get_dissent_label(
    question_texts: list[str], result_line: Optional[str], is_motion_report: bool
) -> str:
    for question_text in question_texts:
        label = _get_label_of_text(question_text)
        if label is not None:
            return label
    result_label = get_division_label(None, result_line)
    if result_label == UNNAMED_VOTE_LABEL and is_motion_report:
        return MOTION_LABEL
    return result_label


# NOTE: a question can quote the words "agreed to" or "read a second time", so only the words outside its quotes say how it was decided
def get_dissent_decision(
    decision_texts: list[str], result_line: Optional[str]
) -> Optional[DissentDecision]:
    texts = [*decision_texts, *([] if result_line is None else [result_line])]
    for printed_text in texts:
        text = _QUOTED_TEXT_PATTERN.sub("", printed_text)
        if _NEGATIVED_PATTERN.search(text) is not None:
            return DissentDecision.NEGATIVED
        if _AGREED_PATTERN.search(text) is not None:
            return DissentDecision.AGREED_TO
    return None


def _join_labels(labels: list[str]) -> str:
    first_label, *other_labels = labels
    parts = [first_label, *[label[0].lower() + label[1:] for label in other_labels]]
    if len(parts) == 1:
        return parts[0]
    return f"{', '.join(parts[:-1])} and {parts[-1]}"


def _join_clause_labels(clause_labels: list[str]) -> str:
    if len(clause_labels) == 1:
        return clause_labels[0]
    clause_numbers = [
        clause_label.removeprefix(_CLAUSES_LABEL).removeprefix(_CLAUSE_LABEL)
        for clause_label in clause_labels
    ]
    return f"{_CLAUSES_LABEL}{_join_labels(clause_numbers)}"


def get_shared_row_label(labels: list[str]) -> str:
    clause_labels = [
        label for label in labels if label.startswith((_CLAUSE_LABEL, _CLAUSES_LABEL))
    ]
    has_both_readings = SECOND_READING_LABEL in labels and THIRD_READING_LABEL in labels
    row_labels: list[str] = []
    if has_both_readings:
        row_labels.append(_SECOND_AND_THIRD_READINGS_LABEL)
    if clause_labels:
        row_labels.append(_join_clause_labels(clause_labels))
    for label in dict.fromkeys(labels):
        if label in clause_labels:
            continue
        if has_both_readings and label in (SECOND_READING_LABEL, THIRD_READING_LABEL):
            continue
        row_labels.append(
            _LABEL_TO_PLURAL_LABEL.get(label, label)
            if labels.count(label) > 1
            else label
        )
    return _join_labels(row_labels)
