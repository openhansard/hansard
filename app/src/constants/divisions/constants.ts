import {
  SECOND_READING_LABEL,
  THIRD_READING_LABEL,
} from '@/constants/bills/constants'
import { DivisionVoteChoice } from '@/constants/divisions/enums'

export const UNMATCHED_NAMES_LABEL = 'Names not matched to members'

export const ALL_DIVISIONS_LINK_LABEL = 'All recorded votes'

// NOTE: stand-ins for the labels of the links to a report's votes, until their wording is written
export const ONLY_VOTE_LINK_LABEL = 'Go to the vote'

export const SECOND_READING_VOTE_LINK_LABEL = SECOND_READING_LABEL

export const THIRD_READING_VOTE_LINK_LABEL = THIRD_READING_LABEL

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
