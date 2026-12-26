import type { DissentData } from '@/api/dissents/getAllDissents'
import type { DivisionData } from '@/api/divisions/getAllDivisions'
import type { PersonDivisionData } from '@/api/people/getPersonDivisions'
import { SECOND_READING_LABEL } from '@/constants/bills/constants'
import type {
  DivisionVoteChoice,
  RecordedDissentChoice,
} from '@/constants/divisions/enums'
import { groupDivisionsByReport } from '@/lib/divisionRows'

interface PersonDivision extends DivisionData {
  vote_choice: DivisionVoteChoice
}

interface PersonVoteReport {
  key: string
  sitting_date: string
  parliament_number: number
  report_slug: string | null
  report_title: string | null
  speech_ordinal: number | null
  label: string
}

export interface PersonCountedVote extends PersonVoteReport {
  division: DivisionData
  dissent: null
  choice: DivisionVoteChoice
}

export interface PersonDissent extends PersonVoteReport {
  division: null
  dissent: DissentData
  choice: RecordedDissentChoice
}

export type PersonVote = PersonCountedVote | PersonDissent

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

function getPersonCountedVotes(
  personDivisions: PersonDivisionData[]
): PersonCountedVote[] {
  const divisions: PersonDivision[] = personDivisions.map(
    (personDivision, index) => ({
      ...personDivision.division,
      is_same_votes_as_second_reading: isListedAsOnSecondReading(
        personDivision,
        personDivisions[index - 1]
      ),
      vote_choice: personDivision.vote_choice,
    })
  )
  return groupDivisionsByReport(divisions)
    .flatMap((group) => group.rows)
    .map(({ division, label }) => ({
      key: `division-${division.id}`,
      sitting_date: division.sitting_date,
      parliament_number: division.parliament_number,
      report_slug: division.report_slug,
      report_title: division.report_title,
      speech_ordinal: division.speech_ordinal,
      label,
      division,
      dissent: null,
      choice: division.vote_choice,
    }))
}

function getPersonDissents(
  dissents: DissentData[],
  personId: number
): PersonDissent[] {
  return dissents.flatMap((dissent) =>
    dissent.members
      .filter((member) => member.person_id === personId)
      .map((member) => ({
        key: `dissent-${dissent.id}`,
        sitting_date: dissent.sitting_date,
        parliament_number: dissent.parliament_number,
        report_slug: dissent.report_slug,
        report_title: dissent.report_title,
        speech_ordinal: dissent.speech_ordinal,
        label: dissent.label,
        division: null,
        dissent,
        choice: member.choice,
      }))
  )
}

// Newest day first, then one report at a time, then the order of its debate
function sortPersonVotes(votes: PersonVote[]): PersonVote[] {
  const reportSlugs = [...new Set(votes.map((vote) => vote.report_slug))]
  return [...votes].sort(
    (first, second) =>
      second.sitting_date.localeCompare(first.sitting_date) ||
      reportSlugs.indexOf(first.report_slug) -
        reportSlugs.indexOf(second.report_slug) ||
      (first.speech_ordinal ?? 0) - (second.speech_ordinal ?? 0)
  )
}

export function getPersonVotes(
  personDivisions: PersonDivisionData[],
  dissents: DissentData[],
  personId: number
): PersonVote[] {
  return sortPersonVotes([
    ...getPersonCountedVotes(personDivisions),
    ...getPersonDissents(dissents, personId),
  ])
}

// One dissent row can hold several questions put one after another, and the
// Recorded votes page counts each
export function countPersonVotes(
  personDivisions: PersonDivisionData[],
  dissents: DissentData[],
  personId: number
): number {
  return getPersonDissents(dissents, personId).reduce(
    (count, { dissent }) => count + dissent.question_count,
    personDivisions.length
  )
}
