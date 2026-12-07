from exceptions.base import AppHttpExceptionBase, ErrorCode


class LegislativeAssemblyNotFoundException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.LEGISLATIVE_ASSEMBLY_NOT_FOUND)


class LegislativeAssemblySittingOutsideTermsException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.LEGISLATIVE_ASSEMBLY_SITTING_OUTSIDE_TERMS)
