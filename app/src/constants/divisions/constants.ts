import { DivisionVoteChoice } from '@/constants/divisions/enums'

export const UNMATCHED_NAMES_LABEL = 'Names not matched to members'

export const ALL_DIVISIONS_LINK_LABEL = 'All divisions'

export const UNCERTAIN_PARTY_NOTE =
  "Uncertain for some. The record doesn't show which party every member in this row belonged to on the day of the vote. Each member's page lists their party changes."

export const DIVISION_SQUARES_PER_RUN = 10

// Kept at _MAX_PAGE_SIZE in api/routers/division.py, the most one page can hold
export const DIVISION_PAGE_SIZE = 100

export const DIVISION_OTHER_ROWS = [
  { choice: DivisionVoteChoice.ABSENT, label: 'Absent' },
  { choice: DivisionVoteChoice.PAIRED, label: 'Paired' },
]
