from exceptions.base import AppHttpExceptionBase, ErrorCode


class BudgetNotFoundException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.BUDGET_NOT_FOUND)
