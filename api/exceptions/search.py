from exceptions.base import AppHttpExceptionBase, ErrorCode


class SearchTimedOutException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_TIMED_OUT)


class SearchBusyException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_BUSY)


class SearchRateLimitedException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_RATE_LIMITED)


class SearchFilterRequiredException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_FILTER_REQUIRED)


class SearchExcludedWordsOnlyException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_EXCLUDED_WORDS_ONLY)


class SearchTooManyAlternativesException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_TOO_MANY_ALTERNATIVES)


class SearchConnectorWithoutOperandException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND)


class SearchWildcardRootTooShortException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_WILDCARD_ROOT_TOO_SHORT)


class SearchTooManyDistanceChecksException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_TOO_MANY_DISTANCE_CHECKS)


class SearchWildcardInNegatedProximityException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_WILDCARD_IN_NEGATED_PROXIMITY)


class SearchConstituencyNotFoundException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_CONSTITUENCY_NOT_FOUND)


class SearchMinistryNotFoundException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_MINISTRY_NOT_FOUND)


class SearchDateRangeReversedException(AppHttpExceptionBase):
    def __init__(self):
        super().__init__(ErrorCode.SEARCH_DATE_RANGE_REVERSED)
