import { DivisionVoteChoice } from '@/constants/divisions/enums'

export const PARTY_NOT_KNOWN_LABEL = 'Party not known'

export const UNCERTAIN_PARTY_NOTE =
  "The record does not settle every Member's party on this day. A Member's page lists their party changes."

export const DIVISION_SQUARES_PER_RUN = 10

export const DIVISION_OTHER_ROWS = [
  { choice: DivisionVoteChoice.ABSENT, label: 'Absent' },
  { choice: DivisionVoteChoice.PAIRED, label: 'Paired' },
]
