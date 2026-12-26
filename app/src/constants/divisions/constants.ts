import {
  SECOND_READING_LABEL,
  THIRD_READING_LABEL,
} from '@/constants/bills/constants'
import {
  DissentDecision,
  DivisionVoteChoice,
  RecordedDissentChoice,
} from '@/constants/divisions/enums'

export const UNMATCHED_NAMES_LABEL = 'Names not matched to members'

export const ALL_DIVISIONS_LINK_LABEL = 'All recorded votes'

export const ONLY_VOTE_LINK_LABEL = 'Go to the vote'

export const SECOND_READING_VOTE_LINK_LABEL = SECOND_READING_LABEL

export const THIRD_READING_VOTE_LINK_LABEL = THIRD_READING_LABEL

export const SECOND_AND_THIRD_READING_LABEL = 'Second and third readings'

// NOTE: the same as _UNNAMED_VOTE_LABEL in api/utils/division_label.py
export const UNNAMED_VOTE_LABEL = 'Vote'

export const DIVISIONS_WORDS_INPUT_ID = 'filter-divisions-title'

export const DEBATE_WORDS_MIN_LENGTH = 2

// Long enough that a word typed at a normal pace sends one search, because the API answers 30 a minute
export const DEBATE_SEARCH_DELAY_MS = 500

export const UNCERTAIN_PARTY_NOTE =
  "Party uncertain: Some votes in this row could belong to another party. The official record doesn't list parties on votes and doesn't always record when a member joined or left a party."

// NOTE: the same as the Paired term in api/middleware/page_text.py
export const PAIRED_DEFINITION =
  'Two members agreed that neither would vote, so one could be away without changing the result. They were counted apart from Ayes, Noes, Abstentions, and Absent, and the number counts members, not pairs.'

export const PERSON_DIVISIONS_NAME_SLOT = '{name}'

export const PERSON_DIVISIONS_EMPTY_TITLE = 'Nothing found'

export const PERSON_DIVISIONS_EMPTY_DESCRIPTION =
  'The archive has no recorded vote that names {name}.'

export const PERSON_DIVISIONS_ERROR_TITLE = "Couldn't load recorded votes"

export const PERSON_DIVISIONS_ERROR_DESCRIPTION = 'Try again in a moment.'

export const DIVISION_VOTE_CHOICE_LABELS: Record<DivisionVoteChoice, string> = {
  [DivisionVoteChoice.AYE]: 'Aye',
  [DivisionVoteChoice.NO]: 'No',
  [DivisionVoteChoice.ABSTAIN]: 'Abstention',
  [DivisionVoteChoice.ABSENT]: 'Absent',
  [DivisionVoteChoice.PAIRED]: 'Paired',
}

export const RECORDED_DISSENT_CHOICE_LABELS: Record<
  RecordedDissentChoice,
  string
> = {
  [RecordedDissentChoice.DISSENT]: 'Dissent',
  [RecordedDissentChoice.ABSTENTION]: 'Abstention',
}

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

export const RECORDED_VOTES_LABEL = 'Recorded votes'

export const COUNTED_VOTES_LABEL = 'Counted votes'

export const DISSENTS_LABEL = 'Dissents and abstentions'

export const UNNAMED_MEMBERS_NOTE = 'The record names only the MPs listed here.'

export const DISSENT_DECISION_NOTES: Record<DissentDecision, string> = {
  [DissentDecision.AGREED_TO]: 'Agreed to by the House without a count.',
  [DissentDecision.NEGATIVED]:
    'Negatived (rejected) by the House without a count.',
}

export const UNPRINTED_DECISION_NOTE = 'Decided by the House without a count.'
