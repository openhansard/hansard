export enum DivisionCountSource {
  PRINTED_LINE = 'PRINTED_LINE',
  SPOKEN_TOTAL = 'SPOKEN_TOTAL',
  MINUTES = 'MINUTES',
}

export enum DivisionListStatus {
  NOT_PRINTED = 'NOT_PRINTED',
  STORED = 'STORED',
  COUNTS_DISAGREE = 'COUNTS_DISAGREE',
  LAYOUT_UNREADABLE = 'LAYOUT_UNREADABLE',
}

export enum DivisionQuestionSource {
  PUT_LINE = 'PUT_LINE',
  CHAIR_STATEMENT = 'CHAIR_STATEMENT',
  MOTION_MOVED = 'MOTION_MOVED',
  NOT_READ = 'NOT_READ',
}

export enum DivisionVoteListSource {
  MINUTES = 'MINUTES',
  HANSARD = 'HANSARD',
}

export enum DivisionVoteChoice {
  AYE = 'AYE',
  NO = 'NO',
  ABSTAIN = 'ABSTAIN',
  ABSENT = 'ABSENT',
  PAIRED = 'PAIRED',
}

// NOTE: a recorded dissent or abstention on a vote the House decided without a count, never a No or an Abstention counted in a division
export enum RecordedDissentChoice {
  DISSENT = 'DISSENT',
  ABSTENTION = 'ABSTENTION',
}

export enum DissentDecision {
  AGREED_TO = 'AGREED_TO',
  NEGATIVED = 'NEGATIVED',
}

export enum MinutesDivisionPairing {
  PAIRED = 'PAIRED',
  NO_MATCHING_DIVISION = 'NO_MATCHING_DIVISION',
  UNEQUAL_NUMBER = 'UNEQUAL_NUMBER',
  TIED = 'TIED',
  ABSTENTIONS_DIFFER = 'ABSTENTIONS_DIFFER',
}

export enum RecordedVotesTab {
  DISSENTS = 'dissents',
}

export enum DivisionCountFilter {
  WITH = 'with',
  WITHOUT = 'without',
}
