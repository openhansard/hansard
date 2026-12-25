import { DivisionVoteChoice } from '@/constants/divisions/enums'

export const UNMATCHED_NAMES_LABEL = 'Names not matched to members'

export const ALL_DIVISIONS_LINK_LABEL = 'All recorded votes'

export const UNCERTAIN_PARTY_NOTE =
  "Party uncertain: Some votes in this row could belong to another party. The official record doesn't list parties on votes and doesn't always record when a member joined or left a party."

// NOTE: the same as the Paired term in api/middleware/page_text.py
export const PAIRED_DEFINITION =
  'Two members agreed that neither would vote, so one could be away without changing the result. They were counted apart from Ayes, Noes, Abstentions, and Absent, and the number counts members, not pairs.'

export const DIVISION_SQUARES_PER_RUN = 10

// Kept at _MAX_PAGE_SIZE in api/routers/division.py, the most one page can hold
export const DIVISION_PAGE_SIZE = 100

export const DIVISION_OTHER_ROWS = [
  { choice: DivisionVoteChoice.ABSENT, label: 'Absent', definition: null },
  {
    choice: DivisionVoteChoice.PAIRED,
    label: 'Paired',
    definition: PAIRED_DEFINITION,
  },
]
