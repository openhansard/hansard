import {
  EX_OFFICIO_MEMBERS_LABEL,
  INDEPENDENT_PARTY,
  NOMINATED_MEMBERS_LABEL,
  SPEAKER_LABEL,
} from '@/constants/seats/constants'
import {
  type ChamberPlan,
  type ChamberSeat,
  ChamberSide,
} from '@/lib/chamberPlan'
import type { PanelMember } from '@/lib/divisionPanel'

const NAME_COLLATION_LOCALE = 'en'

const INDEPENDENT_KEY = 'independent'

export interface ChamberMember extends PanelMember {
  partyOnDay: string
  isSpeaker: boolean
  isFrontBench: boolean
  // The Prime Minister, or the Chief Minister of 1955
  isPrimeMinister: boolean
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

export interface ChamberParties {
  governmentKey: string | null
  // Parties with a minister beside the government party's, seated on its side: the Singapore Alliance in 1955
  coalitionKeys: string[]
  // Every party in seat order: the government party, its coalition, then the opposition from the middle of the front bench opposite, then independents
  partyBlocks: ChamberBlock[]
}

export interface ChamberPlanPlace {
  seat: ChamberSeat
  member: ChamberMember
  block: ChamberBlock
}

export interface ChamberLegendRow {
  block: ChamberBlock
  members: ChamberMember[]
}

export interface ChamberPlanSeating {
  speaker: ChamberMember | null
  places: ChamberPlanPlace[]
  unseated: ChamberMember[]
  // The Speaker, then the parties in seat order, then the officials and the Nominated Members, each with its members in this room
  legendRows: ChamberLegendRow[]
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

// One order for the whole legislature, so a party keeps its place in both rooms of the 14th
export function buildChamberParties(members: ChamberMember[]): ChamberParties {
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
  return {
    governmentKey,
    coalitionKeys,
    partyBlocks: hasIndependents
      ? [...partyBlocks, INDEPENDENT_BLOCK]
      : partyBlocks,
  }
}

// The Speaker takes the chair. The government party takes the Speaker's right: the head of government in the middle seat of the front bench, every minister by party in seat order, then the officials, then its other members bench by bench from the front, each bench from its middle outward.
// Nominated Members take the Speaker's left bench furthest from the Table, overflowing onto the Bar end of the bench in front, as Parliament's July 2026 plan puts them.
// The opposition takes the front bench opposite, the Leader of the Opposition's party (else the largest) from the middle seat, each next party in one run beside it.
// The government side's members who don't fit on the right take the Speaker's left, the front bench opposite last when isFrontRowKept.
// Inside a block, members sit in alphabetical order.
export function seatChamberPlan(
  plan: ChamberPlan,
  members: ChamberMember[],
  nominatedMembers: ChamberMember[],
  parties: ChamberParties,
  isFrontRowKept: boolean
): ChamberPlanSeating {
  const speaker =
    plan.speakerChair === null
      ? null
      : (members.find((member) => member.isSpeaker) ?? null)
  const seated = members
    .filter((member) => member !== speaker)
    .sort(compareChamberMembers)
  const free = [...plan.seats]
  const places: ChamberPlanPlace[] = []
  const unseated: ChamberMember[] = []
  const blocksByKey = new Map(
    parties.partyBlocks.map((block) => [block.key, block])
  )

  function getBlock(member: ChamberMember): ChamberBlock {
    if (member.isExOfficio) return EX_OFFICIO_BLOCK
    if (member.isNominatedOnList || member.nominatedFrom !== null) {
      return NOMINATED_BLOCK
    }
    const block = blocksByKey.get(getPartyKey(member))
    if (block === undefined) {
      throw new Error(`No party block for ${member.name}`)
    }
    return block
  }

  // Seats keep fill order when filtered: bench by bench from the front, each from its middle outward
  function getFreeSeats(isWanted: (seat: ChamberSeat) => boolean) {
    return free.filter(isWanted)
  }

  function placeInOrder(membersToSeat: ChamberMember[], seats: ChamberSeat[]) {
    membersToSeat.forEach((member, index) => {
      const seat = seats[index]
      if (seat === undefined) {
        unseated.push(member)
        return
      }
      free.splice(free.indexOf(seat), 1)
      places.push({ seat, member, block: getBlock(member) })
    })
  }

  const isRight = (seat: ChamberSeat) => seat.side === ChamberSide.RIGHT
  const isLeft = (seat: ChamberSeat) => seat.side === ChamberSide.LEFT
  const isLeftFront = (seat: ChamberSeat) => isLeft(seat) && seat.bench === 0
  const isLeftBehind = (seat: ChamberSeat) => isLeft(seat) && seat.bench > 0
  const exOfficio = seated.filter((member) => member.isExOfficio)
  const listNominated = seated.filter((member) => member.isNominatedOnList)
  const partySeated = seated.filter(
    (member) => !member.isExOfficio && !member.isNominatedOnList
  )
  const sideKeys = [
    ...(parties.governmentKey === null ? [] : [parties.governmentKey]),
    ...parties.coalitionKeys,
  ]
  const oppositionBlocks = parties.partyBlocks.filter(
    (block) => !sideKeys.includes(block.key)
  )

  const ministers = [
    ...partySeated.filter((member) => member.isPrimeMinister),
    ...sideKeys.flatMap((key) =>
      partySeated.filter(
        (member) =>
          member.isFrontBench &&
          !member.isPrimeMinister &&
          getPartyKey(member) === key
      )
    ),
  ]
  placeInOrder([...ministers, ...exOfficio], getFreeSeats(isRight))
  const backbenchers = sideKeys.flatMap((key) =>
    partySeated.filter(
      (member) => !member.isFrontBench && getPartyKey(member) === key
    )
  )
  const rightSeats = getFreeSeats(isRight)
  const overflow = backbenchers.slice(rightSeats.length)
  placeInOrder(backbenchers.slice(0, rightSeats.length), rightSeats)

  const outerBench = plan.benchCount - 1
  placeInOrder(
    [...listNominated, ...nominatedMembers],
    [
      ...getFreeSeats((seat) => isLeft(seat) && seat.bench === outerBench),
      ...getFreeSeats(
        (seat) => isLeft(seat) && seat.bench === outerBench - 1
      ).sort((first, second) => second.x - first.x),
    ]
  )

  let runStart: number | null = null
  let runEnd: number | null = null
  for (const block of oppositionBlocks) {
    const blockMembers = partySeated.filter(
      (member) => getPartyKey(member) === block.key
    )
    if (blockMembers.length === 0) continue
    const ordered = [
      ...blockMembers.filter((member) => member.isLeaderOfOpposition),
      ...blockMembers.filter((member) => !member.isLeaderOfOpposition),
    ]
    const frontSeats = getFreeSeats(isLeftFront)
    const start = runStart
    const end = runEnd
    // A party takes the Bar side of the run only if it fits there, else the Speaker's side, so it stays in one run
    const barSeats =
      end === null
        ? []
        : frontSeats
            .filter((seat) => seat.x > end)
            .sort((first, second) => first.x - second.x)
    const speakerSeats =
      start === null
        ? []
        : frontSeats
            .filter((seat) => seat.x < start)
            .sort((first, second) => second.x - first.x)
    const runSeats =
      start === null || end === null
        ? frontSeats
        : barSeats.length < blockMembers.length &&
            speakerSeats.length >= blockMembers.length
          ? speakerSeats
          : [...barSeats, ...speakerSeats]
    placeInOrder(ordered, [...runSeats, ...getFreeSeats(isLeftBehind)])
    const frontXs = places
      .filter((place) => place.block === block && isLeftFront(place.seat))
      .map((place) => place.seat.x)
    if (frontXs.length > 0) {
      runStart = Math.min(runStart ?? Infinity, ...frontXs)
      runEnd = Math.max(runEnd ?? -Infinity, ...frontXs)
    }
  }

  placeInOrder(
    overflow,
    isFrontRowKept
      ? [...getFreeSeats(isLeftBehind), ...getFreeSeats(isLeftFront)]
      : getFreeSeats(isLeft)
  )

  function listBlockMembers(block: ChamberBlock): ChamberMember[] {
    return places
      .filter((place) => place.block === block)
      .map((place) => place.member)
      .sort(compareChamberMembers)
  }

  // NOTE: the Speaker leads the legend, over every other Member, since the House is theirs. Royce's ruling of 7 Dec 2026.
  const legendRows: ChamberLegendRow[] = [
    ...(speaker === null ? [] : [{ block: SPEAKER_BLOCK, members: [speaker] }]),
    ...parties.partyBlocks.map((block) => ({
      block,
      members: listBlockMembers(block),
    })),
    { block: EX_OFFICIO_BLOCK, members: listBlockMembers(EX_OFFICIO_BLOCK) },
    { block: NOMINATED_BLOCK, members: listBlockMembers(NOMINATED_BLOCK) },
  ].filter((row) => row.members.length > 0)
  return { speaker, places, unseated, legendRows }
}
