from exceptions.base import AppHttpExceptionBase, ErrorCode


class ParliamentNotFoundException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.PARLIAMENT_NOT_FOUND)
