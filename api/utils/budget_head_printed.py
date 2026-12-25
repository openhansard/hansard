_DEVELOPMENT_HEAD_PREFIX = "D"


# NOTE: a development vote can print "D 43" for Head 43, and the printed form is kept
def get_head_printed(head_code: str, heads_printed: list[str]) -> str:
    if head_code in heads_printed:
        return head_code
    return next(
        (
            head_printed
            for head_printed in heads_printed
            if head_printed.removeprefix(_DEVELOPMENT_HEAD_PREFIX).lstrip() == head_code
        ),
        head_code,
    )
