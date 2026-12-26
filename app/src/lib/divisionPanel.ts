import type { ReportDivisionVoteData } from '@/api/reports/getReport'
import { NUMBER_LOCALE } from '@/constants/constants'
import {
  DIVISION_OTHER_ROWS,
  DIVISION_SQUARES_PER_RUN,
  UNCERTAIN_PARTY_NOTE,
  UNMATCHED_NAMES_LABEL,
} from '@/constants/divisions/constants'
import {
  DivisionVoteChoice,
  RecordedDissentChoice,
} from '@/constants/divisions/enums'

export interface PanelMember {
  name: string
  personId: number | null
  personSlug: string | null
  seat: string
}

export type PanelChoice = DivisionVoteChoice | RecordedDissentChoice

export interface DivisionChoiceGroup {
  choice: PanelChoice
  members: PanelMember[]
  runs: PanelMember[][]
}

export interface DivisionRow {
  key: string
  label: string
  definition: string | null
  groups: DivisionChoiceGroup[]
  countText: string
}

export interface DivisionPanelRows {
  partyRows: DivisionRow[]
  otherRows: DivisionRow[]
}

const PARTY_CHOICE_ORDER = [
  DivisionVoteChoice.AYE,
  DivisionVoteChoice.NO,
  DivisionVoteChoice.ABSTAIN,
]
export const NAME_COLLATION_LOCALE = 'en'

const AYE_ONLY_RANK = 0
const SPLIT_RANK = 1
const NO_ONLY_RANK = 2
const ABSTAIN_ONLY_RANK = 3

type PrintedMember = Pick<
  ReportDivisionVoteData,
  'printed_name' | 'person_id' | 'person_slug' | 'person_name' | 'constituency'
>

function buildMember(vote: PrintedMember): PanelMember {
  const isLinked = vote.person_id !== null && vote.person_slug !== null
  return {
    name: isLinked
      ? (vote.person_name ?? vote.printed_name)
      : vote.printed_name,
    personId: vote.person_id,
    personSlug: vote.person_slug,
    seat: vote.constituency,
  }
}

function compareMembers(first: PanelMember, second: PanelMember): number {
  return first.name.localeCompare(second.name, NAME_COLLATION_LOCALE)
}

export function splitIntoRuns<TMember extends PanelMember>(
  members: TMember[]
): TMember[][] {
  const runs: TMember[][] = []
  for (
    let start = 0;
    start < members.length;
    start += DIVISION_SQUARES_PER_RUN
  ) {
    runs.push(members.slice(start, start + DIVISION_SQUARES_PER_RUN))
  }
  return runs
}

export function buildChoiceGroup(
  choice: PanelChoice,
  printedMembers: PrintedMember[]
): DivisionChoiceGroup {
  const members = printedMembers.map(buildMember).sort(compareMembers)
  return { choice, members, runs: splitIntoRuns(members) }
}

function formatChoiceCount(choice: PanelChoice, count: number): string {
  const formattedCount = count.toLocaleString(NUMBER_LOCALE)
  const isOne = count === 1
  switch (choice) {
    case DivisionVoteChoice.AYE:
      return `${formattedCount} ${isOne ? 'Aye' : 'Ayes'}`
    case DivisionVoteChoice.NO:
      return `${formattedCount} ${isOne ? 'No' : 'Noes'}`
    case DivisionVoteChoice.ABSTAIN:
      return `${formattedCount} ${isOne ? 'Abstention' : 'Abstentions'}`
    case RecordedDissentChoice.DISSENT:
      return `${formattedCount} ${isOne ? 'dissent' : 'dissents'}`
    case RecordedDissentChoice.ABSTENTION:
      return `${formattedCount} ${isOne ? 'abstention' : 'abstentions'}`
    default:
      return formattedCount
  }
}

export function buildDivisionCountText(groups: DivisionChoiceGroup[]): string {
  return groups
    .map((group) => formatChoiceCount(group.choice, group.members.length))
    .join(', ')
}

function buildGroups(
  votes: ReportDivisionVoteData[],
  choiceOrder: DivisionVoteChoice[]
): DivisionChoiceGroup[] {
  return choiceOrder
    .map((choice) =>
      buildChoiceGroup(
        choice,
        votes.filter((vote) => vote.vote_choice === choice)
      )
    )
    .filter((group) => group.members.length > 0)
}

function getGroupRank(votes: ReportDivisionVoteData[]): number {
  const hasAye = votes.some(
    (vote) => vote.vote_choice === DivisionVoteChoice.AYE
  )
  const hasNo = votes.some((vote) => vote.vote_choice === DivisionVoteChoice.NO)
  if (hasAye && hasNo) return SPLIT_RANK
  if (hasAye) return AYE_ONLY_RANK
  if (hasNo) return NO_ONLY_RANK
  return ABSTAIN_ONLY_RANK
}

interface PartyBucket {
  party: string | null
  votes: ReportDivisionVoteData[]
}

function comparePartyBuckets(first: PartyBucket, second: PartyBucket): number {
  if (first.party === null) return 1
  if (second.party === null) return -1
  return (
    getGroupRank(first.votes) - getGroupRank(second.votes) ||
    second.votes.length - first.votes.length ||
    first.party.localeCompare(second.party, NAME_COLLATION_LOCALE)
  )
}

function buildPartyRows(votes: ReportDivisionVoteData[]): DivisionRow[] {
  const buckets = new Map<string | null, PartyBucket>()
  for (const vote of votes) {
    if (!PARTY_CHOICE_ORDER.includes(vote.vote_choice)) continue
    const bucket = buckets.get(vote.party) ?? { party: vote.party, votes: [] }
    bucket.votes.push(vote)
    buckets.set(vote.party, bucket)
  }
  return [...buckets.values()].sort(comparePartyBuckets).map((bucket) => {
    const groups = buildGroups(bucket.votes, PARTY_CHOICE_ORDER)
    return {
      key: bucket.party ?? UNMATCHED_NAMES_LABEL,
      label: bucket.party ?? UNMATCHED_NAMES_LABEL,
      definition: bucket.votes.some((vote) => vote.is_party_uncertain)
        ? UNCERTAIN_PARTY_NOTE
        : null,
      groups,
      countText: buildDivisionCountText(groups),
    }
  })
}

function buildOtherRows(votes: ReportDivisionVoteData[]): DivisionRow[] {
  return DIVISION_OTHER_ROWS.flatMap(({ choice, label, definition }) => {
    const groups = buildGroups(votes, [choice])
    if (groups.length === 0) return []
    return [
      {
        key: choice,
        label,
        definition,
        groups,
        countText: buildDivisionCountText(groups),
      },
    ]
  })
}

export function buildDivisionPanelRows(
  votes: ReportDivisionVoteData[]
): DivisionPanelRows {
  return { partyRows: buildPartyRows(votes), otherRows: buildOtherRows(votes) }
}
