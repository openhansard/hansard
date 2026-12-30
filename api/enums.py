from enum import StrEnum


class ReportType(StrEnum):
    ORAL_ANSWER = "oral-answer"
    WRITTEN_ANSWER = "written-answer"
    WRITTEN_ANSWER_TO_ORAL_QUESTION = "written-answer-na"
    CLARIFICATION = "clarification"
    MOTION = "motion"
    ADJOURNMENT_MATTER = "matter-adj"
    BILL = "bill"
    BILL_INTRODUCTION = "bill-intro"
    MINISTERIAL_STATEMENT = "ministerial-statement"
    WRITTEN_STATEMENT = "written-statement"
    BUDGET = "budget"
    SPEAKER = "speaker"
    DEPUTY_SPEAKER = "deputy-speaker"
    PERSONAL_EXPLANATION = "personal-explanation"
    POINT_OF_ORDER = "point-of-order"
    TRIBUTE = "tribute"
    PRESIDENT_ADDRESS = "president-address"
    PETITION = "petition"
    ADMIN_OATHS = "admin-oaths"
    OBITUARY_SPEECH = "obituary-speech"
    YANG_DI_MESSAGE = "yang-di-message"
    MISCELLANEOUS = "misc"
    ASSENT_TO_BILLS_PASSED = "atbp"


class ReportTypeGroup(StrEnum):
    QUESTION = "question"
    BILLS_AND_BUDGET = "bills-and-budget"
    STATEMENT = "statement"
    PROCEEDING = "proceeding"


SearchReportType = ReportType | ReportTypeGroup


class SearchSort(StrEnum):
    RELEVANCE = "relevance"
    DATE = "date"
    OLDEST = "oldest"


class PersonReportFilter(StrEnum):
    ASKED = "asked"


class SearchEndpoint(StrEnum):
    SPEECHES = "/search/speeches"
    REPORTS = "/search/reports"
    REPORT_MATCHES = "/search/report-matches"
    DIVISIONS = "/search/divisions"
    ABSENT_WORDS = "/search/absent-words"
    MATCHED_WORDS = "/reports/{report_slug}/matched-words"


class SpeechKind(StrEnum):
    SPEECH = "SPEECH"
    PROCEDURAL = "PROCEDURAL"
    CHAMBER_EVENT = "CHAMBER_EVENT"
    EDITORIAL_NOTE = "EDITORIAL_NOTE"
    DOCUMENT_TEXT = "DOCUMENT_TEXT"
    HEADING = "HEADING"
    UNCLASSIFIED = "UNCLASSIFIED"


class ColumnNote(StrEnum):
    LIKELY_MISPRINT = "LIKELY_MISPRINT"
    SPEAKER_NAMED_IN_COLUMN_BEFORE = "SPEAKER_NAMED_IN_COLUMN_BEFORE"
    PRINTED_WITH_L_FOR_1 = "PRINTED_WITH_L_FOR_1"


class PictureKind(StrEnum):
    TABLE = "TABLE"
    DIVISION_LIST = "DIVISION_LIST"
    TEXT = "TEXT"
    OTHER = "OTHER"


class DatePrecision(StrEnum):
    DAY = "DAY"
    MONTH = "MONTH"


class PersonNameSpellingKind(StrEnum):
    CANONICAL = "CANONICAL"
    OTHER_SPELLING = "OTHER_SPELLING"
    TRANSLITERATION = "TRANSLITERATION"
    OTHER_NAME = "OTHER_NAME"


class AttachedFileKind(StrEnum):
    ANNEX = "ANNEX"
    VERNACULAR = "VERNACULAR"


class AttachedFileAddressFinding(StrEnum):
    ANSWERED = "ANSWERED"
    UNPROVEN = "UNPROVEN"
    FAILED = "FAILED"


class SpeechLinkStatus(StrEnum):
    FOUND = "found"
    MOVED = "moved"
    MISSING = "missing"


class PreviewType(StrEnum):
    ARTICLE = "article"
    WEBSITE = "website"


class RefreshRunStatus(StrEnum):
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    HALTED = "HALTED"
    FAILED = "FAILED"


class ReportLinkType(StrEnum):
    CORRECTION = "CORRECTION"
    REPLY = "REPLY"
    CONTINUATION = "CONTINUATION"


class ReportLinkRelation(StrEnum):
    CORRECTS = "corrects"
    CORRECTED_BY = "corrected_by"
    REFERS_TO = "refers_to"
    CONTINUES = "continues"
    REFERS_TO_CORRECTED_BY = "refers_to_corrected_by"


class RepeatKind(StrEnum):
    DEFERRED = "DEFERRED"
    WRITTEN_COPY = "WRITTEN_COPY"
    CONTINUED = "CONTINUED"
    FURTHER_INFORMATION = "FURTHER_INFORMATION"
    TAKEN_IN_STATEMENT = "TAKEN_IN_STATEMENT"


class LeaveEntryFormat(StrEnum):
    STRUCTURED_LIST = "STRUCTURED_LIST"
    PROSE_RANGE = "PROSE_RANGE"
    PROSE_SINGLE_DAY = "PROSE_SINGLE_DAY"
    PROSE_DAY_LIST = "PROSE_DAY_LIST"
    PROSE_DURATION = "PROSE_DURATION"
    PROSE_MIXED = "PROSE_MIXED"
    TABLE_ROW = "TABLE_ROW"
    UNREAD = "UNREAD"


class LeaveNameSource(StrEnum):
    PRINTED = "PRINTED"
    CARRIED_FROM_ROW_ABOVE = "CARRIED_FROM_ROW_ABOVE"
    NONE = "NONE"


class LeaveYearSource(StrEnum):
    NEAREST_TO_SITTING = "NEAREST_TO_SITTING"
    PRINTED_IN_ENTRY = "PRINTED_IN_ENTRY"
    PRINTED_COLUMN_HEADING = "PRINTED_COLUMN_HEADING"


class LeaveOfficeSource(StrEnum):
    PRINTED_ON_ENTRY = "PRINTED_ON_ENTRY"
    ATTENDANCE_LIST = "ATTENDANCE_LIST"


class BillStage(StrEnum):
    FIRST_READING = "FIRST_READING"
    SECOND_READING_ORDER = "SECOND_READING_ORDER"
    SECOND_READING_AGREED = "SECOND_READING_AGREED"
    THIRD_READING = "THIRD_READING"
    THIRD_READING_ORDER = "THIRD_READING_ORDER"


class BillReportRole(StrEnum):
    READING = "READING"
    BUDGET_DEBATE = "BUDGET_DEBATE"


class BudgetReportKind(StrEnum):
    STATEMENT = "STATEMENT"
    STATEMENT_DEBATE = "STATEMENT_DEBATE"
    HEAD_DEBATE = "HEAD_DEBATE"
    HEADS_TOGETHER = "HEADS_TOGETHER"
    ESTIMATES = "ESTIMATES"
    SUPPLY_BILL = "SUPPLY_BILL"


class BudgetLineKind(StrEnum):
    HEAD_VOTE = "HEAD_VOTE"
    HEAD_IN_BLOCK = "HEAD_IN_BLOCK"
    TOTAL = "TOTAL"


class BudgetSide(StrEnum):
    MAIN = "MAIN"
    DEVELOPMENT = "DEVELOPMENT"


class BudgetLineFlag(StrEnum):
    NO_FIGURE_PRINTED = "NO_FIGURE_PRINTED"
    NO_DOLLAR_SIGN = "NO_DOLLAR_SIGN"
    DOUBLED_DOLLAR_SIGN = "DOUBLED_DOLLAR_SIGN"
    FIGURE_MISPRINTED = "FIGURE_MISPRINTED"
    HEAD_NUMBER_MISPRINTED = "HEAD_NUMBER_MISPRINTED"
    WRONG_HEAD = "WRONG_HEAD"


class PutForwardKind(StrEnum):
    BILL = "BILL"
    MOTION = "MOTION"
    AMENDMENT = "AMENDMENT"
    ADJOURNMENT_MATTER = "ADJOURNMENT_MATTER"
    LEAVE_MOTION = "LEAVE_MOTION"
    PETITION = "PETITION"


class PutForwardRole(StrEnum):
    MOVER = "MOVER"
    ALSO_NAMED = "ALSO_NAMED"
    STAND_IN = "STAND_IN"
    SECOND_READING_MOVER = "SECOND_READING_MOVER"


class PutForwardOutcome(StrEnum):
    AGREED = "AGREED"
    AGREED_AS_AMENDED = "AGREED_AS_AMENDED"
    NEGATIVED = "NEGATIVED"
    WITHDRAWN = "WITHDRAWN"
    CANNOT_BE_MOVED = "CANNOT_BE_MOVED"
    NOT_MOVED = "NOT_MOVED"
    RESOLVED = "RESOLVED"
    LAPSED = "LAPSED"
    REFERRED = "REFERRED"


class AmendmentTarget(StrEnum):
    BILL = "BILL"
    MOTION = "MOTION"


class AmendmentOutcome(StrEnum):
    AGREED = "AGREED"
    NEGATIVED = "NEGATIVED"
    WITHDRAWN = "WITHDRAWN"
    CANNOT_BE_MOVED = "CANNOT_BE_MOVED"
    NOT_MOVED = "NOT_MOVED"
    NO_DECISION = "NO_DECISION"


class MotionResultKind(StrEnum):
    AGREED = "AGREED"
    AGREED_AS_AMENDED = "AGREED_AS_AMENDED"
    NEGATIVED = "NEGATIVED"
    WITHDRAWN = "WITHDRAWN"
    NOT_MOVED = "NOT_MOVED"
    RESOLVED = "RESOLVED"
    LAPSED = "LAPSED"
    REFERRED = "REFERRED"


class BillReportPart(StrEnum):
    SECOND_AND_THIRD_READING = "SECOND_AND_THIRD_READING"
    MINISTERS_REPLY = "MINISTERS_REPLY"
    SECOND_READING_DEBATE_RESUMED = "SECOND_READING_DEBATE_RESUMED"


class ActHistoryEntryKind(StrEnum):
    ACT = "ACT"
    ORDINANCE = "ORDINANCE"
    REVISED_EDITION = "REVISED_EDITION"
    SUBSIDIARY_LEGISLATION = "SUBSIDIARY_LEGISLATION"
    OTHER = "OTHER"


class BillLinkSource(StrEnum):
    FIRST_READING_DATE = "FIRST_READING_DATE"
    THIRD_READING_DATE = "THIRD_READING_DATE"
    SECOND_READING_DATE = "SECOND_READING_DATE"
    LOOSE_TITLE_READING_DATES = "LOOSE_TITLE_READING_DATES"
    SIMILAR_TITLE_READING_DATES = "SIMILAR_TITLE_READING_DATES"
    HAND_KEPT = "HAND_KEPT"
    BILL_NUMBER_PASSING_DATE = "BILL_NUMBER_PASSING_DATE"


class OfficeClass(StrEnum):
    PRIME_MINISTER = "PRIME_MINISTER"
    DEPUTY_PRIME_MINISTER = "DEPUTY_PRIME_MINISTER"
    MINISTER = "MINISTER"
    SENIOR_MINISTER_OF_STATE = "SENIOR_MINISTER_OF_STATE"
    MINISTER_OF_STATE = "MINISTER_OF_STATE"
    SENIOR_PARLIAMENTARY_SECRETARY = "SENIOR_PARLIAMENTARY_SECRETARY"
    PARLIAMENTARY_SECRETARY = "PARLIAMENTARY_SECRETARY"
    OTHER = "OTHER"


class AttendanceOfficeSource(StrEnum):
    AFTER_CONSTITUENCY_BRACKET = "AFTER_CONSTITUENCY_BRACKET"
    AFTER_NAME_COMMA = "AFTER_NAME_COMMA"
    CHAIR_FORM = "CHAIR_FORM"
    BEFORE_EX_OFFICIO_BRACKET = "BEFORE_EX_OFFICIO_BRACKET"


class OfficeTitleMinistrySource(StrEnum):
    CLOSED_LIST_RULE = "CLOSED_LIST_RULE"
    HAND_KEPT_TITLE = "HAND_KEPT_TITLE"


class ParticipantRole(StrEnum):
    ASKER = "ASKER"
    ABSENT_FILER = "ABSENT_FILER"
    READER = "READER"
    ASKER_FOLLOW_UP = "ASKER_FOLLOW_UP"
    SUPPLEMENTARY = "SUPPLEMENTARY"
    ANSWERER = "ANSWERER"
    CHAIR = "CHAIR"
    UNLABELLED = "UNLABELLED"


class OfficeMisreadNeighbourSide(StrEnum):
    BOTH = "BOTH"
    BEFORE = "BEFORE"
    AFTER = "AFTER"


class DivisionCountSource(StrEnum):
    PRINTED_LINE = "PRINTED_LINE"
    SPOKEN_TOTAL = "SPOKEN_TOTAL"
    MINUTES = "MINUTES"


class DivisionListStatus(StrEnum):
    NOT_PRINTED = "NOT_PRINTED"
    STORED = "STORED"
    COUNTS_DISAGREE = "COUNTS_DISAGREE"
    LAYOUT_UNREADABLE = "LAYOUT_UNREADABLE"


class DivisionQuestionSource(StrEnum):
    PUT_LINE = "PUT_LINE"
    CHAIR_STATEMENT = "CHAIR_STATEMENT"
    MOTION_MOVED = "MOTION_MOVED"
    NOT_READ = "NOT_READ"


class RecordedDissentChoice(StrEnum):
    DISSENT = "DISSENT"
    ABSTENTION = "ABSTENTION"


class RecordedDissentSource(StrEnum):
    HANSARD = "HANSARD"
    MINUTES = "MINUTES"


class DissentDecision(StrEnum):
    AGREED_TO = "AGREED_TO"
    NEGATIVED = "NEGATIVED"


class DivisionVoteListSource(StrEnum):
    MINUTES = "MINUTES"
    HANSARD = "HANSARD"


class DivisionVoteChoice(StrEnum):
    AYE = "AYE"
    NO = "NO"
    ABSTAIN = "ABSTAIN"
    ABSENT = "ABSENT"
    PAIRED = "PAIRED"


class MinutesDivisionPairing(StrEnum):
    PAIRED = "PAIRED"
    NO_MATCHING_DIVISION = "NO_MATCHING_DIVISION"
    UNEQUAL_NUMBER = "UNEQUAL_NUMBER"
    TIED = "TIED"
    ABSTENTIONS_DIFFER = "ABSTENTIONS_DIFFER"


class MinutesStatus(StrEnum):
    NOT_YET_LISTED = "NOT_YET_LISTED"
    LISTED = "LISTED"
    TEXT_STORED = "TEXT_STORED"
    FILE_NOT_FOUND = "FILE_NOT_FOUND"
    NEEDS_REVIEW = "NEEDS_REVIEW"


class MinutesFileFormat(StrEnum):
    PDF = "PDF"
    WORD = "WORD"


class MinistrySeeAlsoKind(StrEnum):
    RENAMED = "RENAMED"
    FORMED_FROM = "FORMED_FROM"


class MinistrySeeAlsoDirection(StrEnum):
    TO_OTHER = "TO_OTHER"
    FROM_OTHER = "FROM_OTHER"


class ReportRecheckOutcome(StrEnum):
    SAME = "SAME"
    CHANGED = "CHANGED"
    NO_TEXT = "NO_TEXT"


class OrganisationStatus(StrEnum):
    CURRENT = "current"
    FORMER = "former"
    UNKNOWN = ""


class OrganisationListing(StrEnum):
    LISTED = "yes"
    FOLDED = "folded"
    LEFT_OFF = "no"
