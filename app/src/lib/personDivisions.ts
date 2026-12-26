import type { DivisionData } from '@/api/divisions/getAllDivisions'
import type { PersonDivisionData } from '@/api/people/getPersonDivisions'
import { SECOND_READING_LABEL } from '@/constants/bills/constants'
import type { DivisionVoteChoice } from '@/constants/divisions/enums'

export interface PersonVote extends DivisionData {
  vote_choice: DivisionVoteChoice
}

// NOTE: the API compares who voted Aye, No or Abstention, so this member can still be Absent on one reading and Paired on the other, or be missing from the second reading's list
function isListedAsOnSecondReading(
  personDivision: PersonDivisionData,
  previous: PersonDivisionData | undefined
): boolean {
  return (
    personDivision.division.is_same_votes_as_second_reading === true &&
    previous?.division.label === SECOND_READING_LABEL &&
    previous.vote_choice === personDivision.vote_choice
  )
}

export function getPersonVotes(
  personDivisions: PersonDivisionData[]
): PersonVote[] {
  return personDivisions.map((personDivision, index) => ({
    ...personDivision.division,
    is_same_votes_as_second_reading: isListedAsOnSecondReading(
      personDivision,
      personDivisions[index - 1]
    ),
    vote_choice: personDivision.vote_choice,
  }))
}
