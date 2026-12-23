import re

from enums import BillStage

_FIRST_READING_LABEL = "First reading"
_SECOND_READING_LABEL = "Second reading"
_THIRD_READING_LABEL = "Third reading"
_SECOND_READING_CONTINUED_LABEL = "Second reading continued"
_THIRD_READING_CONTINUED_LABEL = "Third reading continued"
_DEBATE_LABEL = "Debate"
_APPENDIX_LABEL = "Appendix"
_APPENDIX_TITLE_PATTERN = re.compile(r"^appendix\b", re.IGNORECASE)


def get_bill_reading_label(
    stages: list[BillStage], title: str, earlier_stages: set[BillStage]
) -> str:
    is_continued = (
        BillStage.SECOND_READING_ORDER in earlier_stages
        and BillStage.SECOND_READING_AGREED not in earlier_stages
    )
    is_third_reading_continued = (
        BillStage.THIRD_READING_ORDER in earlier_stages
        and BillStage.THIRD_READING not in earlier_stages
    )
    unnamed_label = _SECOND_READING_CONTINUED_LABEL if is_continued else _DEBATE_LABEL
    second_reading_label = (
        _SECOND_READING_CONTINUED_LABEL if is_continued else _SECOND_READING_LABEL
    )
    third_reading_label = (
        _THIRD_READING_CONTINUED_LABEL
        if is_third_reading_continued
        else _THIRD_READING_LABEL
    )
    is_second_reading_order = BillStage.SECOND_READING_ORDER in stages
    is_second_reading_agreed = BillStage.SECOND_READING_AGREED in stages
    is_third_reading = (
        BillStage.THIRD_READING_ORDER in stages or BillStage.THIRD_READING in stages
    )
    labelled_conditions = [
        (BillStage.FIRST_READING in stages, _FIRST_READING_LABEL),
        (is_second_reading_order, _SECOND_READING_LABEL),
        (
            not is_second_reading_order and is_second_reading_agreed,
            second_reading_label,
        ),
        (is_third_reading, third_reading_label),
    ]
    labels = [label for is_present, label in labelled_conditions if is_present]
    if labels == []:
        if _APPENDIX_TITLE_PATTERN.match(title) is not None:
            return _APPENDIX_LABEL
        if is_third_reading_continued:
            return _THIRD_READING_CONTINUED_LABEL
        return unnamed_label
    return ", ".join(labels)
