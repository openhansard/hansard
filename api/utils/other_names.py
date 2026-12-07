_OTHER_SPELLING_LABEL = "Also spelled"
_OTHER_NAME_LABEL = "Also printed as"
_OTHER_NAME_SEPARATOR = ", "
_OTHER_NAME_LINE_SEPARATOR = ". "


def get_other_names_line(other_spellings: list[str], other_names: list[str]) -> str:
    return _OTHER_NAME_LINE_SEPARATOR.join(
        [
            *(
                [
                    f"{_OTHER_SPELLING_LABEL} {_OTHER_NAME_SEPARATOR.join(other_spellings)}"
                ]
                if other_spellings
                else []
            ),
            *(
                [f"{_OTHER_NAME_LABEL} {_OTHER_NAME_SEPARATOR.join(other_names)}"]
                if other_names
                else []
            ),
        ]
    )
