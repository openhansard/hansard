export enum ReportType {
  ORAL_ANSWER = 'oral-answer',
  WRITTEN_ANSWER = 'written-answer',
  WRITTEN_ANSWER_NA = 'written-answer-na',
  CLARIFICATION = 'clarification',
  MOTION = 'motion',
  MATTER_ADJ = 'matter-adj',
  BILL = 'bill',
  BILL_INTRO = 'bill-intro',
  MINISTERIAL_STATEMENT = 'ministerial-statement',
  WRITTEN_STATEMENT = 'written-statement',
  BUDGET = 'budget',
  SPEAKER = 'speaker',
  DEPUTY_SPEAKER = 'deputy-speaker',
  PERSONAL_EXPLANATION = 'personal-explanation',
  POINT_OF_ORDER = 'point-of-order',
  TRIBUTE = 'tribute',
  PRESIDENT_ADDRESS = 'president-address',
  PETITION = 'petition',
  ADMIN_OATHS = 'admin-oaths',
  OBITUARY_SPEECH = 'obituary-speech',
  YANG_DI_MESSAGE = 'yang-di-message',
  MISC = 'misc',
  ATBP = 'atbp',
}

export enum ReportTypeGroup {
  QUESTION = 'question',
  BILLS_AND_BUDGET = 'bills-and-budget',
  STATEMENT = 'statement',
  PROCEEDING = 'proceeding',
}

export enum TranscriptSegmentKind {
  TEXT = 'text',
  BOLD = 'bold',
  ITALIC = 'italic',
}

export enum PictureKind {
  TABLE = 'TABLE',
  DIVISION_LIST = 'DIVISION_LIST',
  TEXT = 'TEXT',
  OTHER = 'OTHER',
}

export enum SpeechKind {
  SPEECH = 'SPEECH',
  PROCEDURAL = 'PROCEDURAL',
  CHAMBER_EVENT = 'CHAMBER_EVENT',
  EDITORIAL_NOTE = 'EDITORIAL_NOTE',
  DOCUMENT_TEXT = 'DOCUMENT_TEXT',
  HEADING = 'HEADING',
  UNCLASSIFIED = 'UNCLASSIFIED',
}

export enum ColumnNote {
  LIKELY_MISPRINT = 'LIKELY_MISPRINT',
  SPEAKER_NAMED_IN_COLUMN_BEFORE = 'SPEAKER_NAMED_IN_COLUMN_BEFORE',
  PRINTED_WITH_L_FOR_1 = 'PRINTED_WITH_L_FOR_1',
}

export enum SpeechLinkStatus {
  FOUND = 'found',
  MOVED = 'moved',
  MISSING = 'missing',
}

export enum ReportLinkRelation {
  CORRECTS = 'corrects',
  CORRECTED_BY = 'corrected_by',
  REFERS_TO = 'refers_to',
  CONTINUES = 'continues',
  REFERS_TO_CORRECTED_BY = 'refers_to_corrected_by',
}

export enum RepeatKind {
  DEFERRED = 'DEFERRED',
  WRITTEN_COPY = 'WRITTEN_COPY',
  CONTINUED = 'CONTINUED',
  FURTHER_INFORMATION = 'FURTHER_INFORMATION',
  TAKEN_IN_STATEMENT = 'TAKEN_IN_STATEMENT',
}

export enum SpeakerLabelSource {
  PRINTED = 'printed',
  CREDITED_WITHOUT_LABEL = 'credited-without-label',
  NOT_RECORDED = 'not-recorded',
  NONE = 'none',
}

export enum TranscriptStyle {
  BODY = 'body',
  MUTED = 'muted',
  STAGE_DIRECTION = 'stage-direction',
  FOOTNOTE = 'footnote',
  QUOTED = 'quoted',
  HEADING = 'heading',
}
