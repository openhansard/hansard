import {
  EX_OFFICIO_MEMBERS_LABEL,
  INDEPENDENT_PARTY,
  NOMINATED_MEMBERS_LABEL,
  SPEAKER_LABEL,
} from '@/constants/seats/constants'
import type { PanelMember } from '@/lib/divisionPanel'

const NAME_COLLATION_LOCALE = 'en'

const INDEPENDENT_KEY = 'independent'

export interface ChamberMember extends PanelMember {
  partyOnDay: string
  isSpeaker: boolean
  isFrontBench: boolean
  isLeaderOfOpposition: boolean
  // The date a Nominated Member who joined after the opening first sat
  nominatedFrom: string | null
  // The 1955 list's three officials, and its appointed members with no party
  isExOfficio: boolean
  isNominatedOnList: boolean
}

export enum ChamberBlockKind {
  PARTY = 'party',
  SPEAKER = 'speaker',
  NOMINATED = 'nominated',
  EX_OFFICIO = 'ex-officio',
}

export interface ChamberBlock {
  key: string
  label: string
  kind: ChamberBlockKind
}

export interface ChamberRow {
  block: ChamberBlock
  members: ChamberMember[]
}

export const SPEAKER_BLOCK: ChamberBlock = {
  key: 'speaker',
  label: SPEAKER_LABEL,
  kind: ChamberBlockKind.SPEAKER,
}

export const NOMINATED_BLOCK: ChamberBlock = {
  key: 'nominated',
  label: NOMINATED_MEMBERS_LABEL,
  kind: ChamberBlockKind.NOMINATED,
}

export const EX_OFFICIO_BLOCK: ChamberBlock = {
  key: 'ex-officio',
  label: EX_OFFICIO_MEMBERS_LABEL,
  kind: ChamberBlockKind.EX_OFFICIO,
}

const INDEPENDENT_BLOCK: ChamberBlock = {
  key: INDEPENDENT_KEY,
  label: INDEPENDENT_PARTY,
  kind: ChamberBlockKind.PARTY,
}

export function compareChamberMembers(
  first: ChamberMember,
  second: ChamberMember
): number {
  return first.name.localeCompare(second.name, NAME_COLLATION_LOCALE)
}

// Independents, and any member with no party on the day, share one block
function getPartyKey(member: ChamberMember): string {
  if (member.partyOnDay === '' || member.partyOnDay === INDEPENDENT_PARTY) {
    return INDEPENDENT_KEY
  }
  return member.partyOnDay
}

function isPartyMember(member: ChamberMember): boolean {
  return !member.isSpeaker && !member.isExOfficio && !member.isNominatedOnList
}

function countByPartyKey(members: ChamberMember[]): Map<string, number> {
  const counts = new Map<string, number>()
  for (const member of members) {
    const key = getPartyKey(member)
    counts.set(key, (counts.get(key) ?? 0) + 1)
  }
  return counts
}

function getMostCommonPartyKey(members: ChamberMember[]): string | null {
  const counts = [...countByPartyKey(members)].sort(
    (first, second) => second[1] - first[1] || first[0].localeCompare(second[0])
  )
  return counts.length > 0 ? counts[0][0] : null
}

// Every party in seat order: the government party, its coalition (parties with a minister beside the government party's, seated on its side: the Singapore Alliance in 1955), then the opposition from the middle of the front bench opposite, then independents.
// One order for the whole legislature, so a party keeps its place in both rooms of the 14th
export function buildChamberParties(members: ChamberMember[]): ChamberBlock[] {
  const seatable = members.filter(isPartyMember)
  const partied = seatable.filter(
    (member) => getPartyKey(member) !== INDEPENDENT_KEY
  )
  const frontBench = partied.filter((member) => member.isFrontBench)
  const governmentKey =
    getMostCommonPartyKey(frontBench) ?? getMostCommonPartyKey(partied)
  const coalitionKeys = [...new Set(frontBench.map(getPartyKey))]
    .filter((key) => key !== governmentKey)
    .sort()
  const leader = partied.find((member) => member.isLeaderOfOpposition)
  const leaderKey = leader === undefined ? null : getPartyKey(leader)
  const counts = countByPartyKey(partied)
  const oppositionKeys = [...counts.keys()]
    .filter((key) => key !== governmentKey && !coalitionKeys.includes(key))
    .sort(
      (first, second) =>
        Number(second === leaderKey) - Number(first === leaderKey) ||
        counts.get(second)! - counts.get(first)! ||
        first.localeCompare(second)
    )
  const partyBlocks = [
    ...(governmentKey === null ? [] : [governmentKey]),
    ...coalitionKeys,
    ...oppositionKeys,
  ].map((key) => ({ key, label: key, kind: ChamberBlockKind.PARTY }))
  const hasIndependents = seatable.some(
    (member) => getPartyKey(member) === INDEPENDENT_KEY
  )
  return hasIndependents ? [...partyBlocks, INDEPENDENT_BLOCK] : partyBlocks
}

// A Speaker with no party, then each party in seat order, then the officials and the Nominated Members, each with its members in this room in name order
export function buildChamberRows(
  members: ChamberMember[],
  nominatedMembers: ChamberMember[],
  partyBlocks: ChamberBlock[]
): ChamberRow[] {
  const blocksByKey = new Map(partyBlocks.map((block) => [block.key, block]))

  function getBlock(member: ChamberMember): ChamberBlock {
    if (member.isExOfficio) return EX_OFFICIO_BLOCK
    if (member.isNominatedOnList || member.nominatedFrom !== null) {
      return NOMINATED_BLOCK
    }
    const block = blocksByKey.get(getPartyKey(member))
    // NOTE: a Speaker is counted in their party's row, as Royce ruled on 9 Dec 2026 (inbox round 152). A Speaker with no party, from outside the House, keeps a row of their own at the top, since the House is theirs (Royce's ruling of 7 Dec 2026)
    if (
      member.isSpeaker &&
      (block === undefined || block === INDEPENDENT_BLOCK)
    ) {
      return SPEAKER_BLOCK
    }
    if (block === undefined) {
      throw new Error(`No party block for ${member.name}`)
    }
    return block
  }

  const listed = [...members, ...nominatedMembers].sort(compareChamberMembers)
  return [SPEAKER_BLOCK, ...partyBlocks, EX_OFFICIO_BLOCK, NOMINATED_BLOCK]
    .map((block) => ({
      block,
      members: listed.filter((member) => getBlock(member) === block),
    }))
    .filter((row) => row.members.length > 0)
}
