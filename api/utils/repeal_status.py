_REPEAL_STATUS_OPENING = "("
_REPEAL_STATUS_CLOSING = ")"


def get_repeal_status(printed_title: str) -> str:
    printed_status = printed_title.rsplit(_REPEAL_STATUS_OPENING, 1)[-1]
    return printed_status.removesuffix(_REPEAL_STATUS_CLOSING)


def get_title_without_repeal_status(printed_title: str) -> str:
    return printed_title.rsplit(_REPEAL_STATUS_OPENING, 1)[0].rstrip()
