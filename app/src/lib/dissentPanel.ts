import type { DissentMemberData } from '@/api/dissents/getAllDissents'
import { UNMATCHED_NAMES_LABEL } from '@/constants/divisions/constants'
import { RecordedDissentChoice } from '@/constants/divisions/enums'
import {
  buildChoiceGroup,
  buildDivisionCountText,
  NAME_COLLATION_LOCALE,
  type DivisionRow,
} from '@/lib/divisionPanel'

const CHOICE_ORDER = [
  RecordedDissentChoice.DISSENT,
  RecordedDissentChoice.ABSTENTION,
]

interface PartyBucket {
  party: string | null
  members: DissentMemberData[]
}

function countDissents(bucket: PartyBucket): number {
  return bucket.members.filter(
    (member) => member.choice === RecordedDissentChoice.DISSENT
  ).length
}

function comparePartyBuckets(first: PartyBucket, second: PartyBucket): number {
  if (first.party === null) return 1
  if (second.party === null) return -1
  return (
    countDissents(second) - countDissents(first) ||
    second.members.length - first.members.length ||
    first.party.localeCompare(second.party, NAME_COLLATION_LOCALE)
  )
}

export function buildDissentPanelRows(
  members: DissentMemberData[]
): DivisionRow[] {
  const buckets = new Map<string | null, PartyBucket>()
  for (const member of members) {
    const bucket = buckets.get(member.party) ?? {
      party: member.party,
      members: [],
    }
    bucket.members.push(member)
    buckets.set(member.party, bucket)
  }
  return [...buckets.values()].sort(comparePartyBuckets).map((bucket) => {
    const groups = CHOICE_ORDER.map((choice) =>
      buildChoiceGroup(
        choice,
        bucket.members.filter((member) => member.choice === choice)
      )
    ).filter((group) => group.members.length > 0)
    return {
      key: bucket.party ?? UNMATCHED_NAMES_LABEL,
      label: bucket.party ?? UNMATCHED_NAMES_LABEL,
      definition: null,
      groups,
      countText: buildDivisionCountText(groups),
    }
  })
}
