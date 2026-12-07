import { buildChamberPlan, ChamberSide } from '@/lib/chamberPlan'
import {
  buildChamberParties,
  ChamberBlockKind,
  type ChamberMember,
  compareChamberMembers,
  NOMINATED_BLOCK,
  seatChamberPlan,
  SPEAKER_BLOCK,
} from '@/lib/chamberPlanSeats'
import { describe, expect, it } from 'vitest'

function buildMember(
  name: string,
  partyOnDay: string,
  overrides: Partial<ChamberMember> = {}
): ChamberMember {
  return {
    name,
    personId: null,
    personSlug: null,
    seat: '',
    partyOnDay,
    isSpeaker: false,
    isFrontBench: false,
    isPrimeMinister: false,
    isLeaderOfOpposition: false,
    nominatedFrom: null,
    isExOfficio: false,
    isNominatedOnList: false,
    ...overrides,
  }
}

function buildMembers(prefix: string, partyOnDay: string, count: number) {
  return Array.from({ length: count }, (_, index) =>
    buildMember(`${prefix} ${String(index).padStart(3, '0')}`, partyOnDay)
  )
}

function seat(
  members: ChamberMember[],
  nominatedMembers: ChamberMember[] = [],
  isFrontRowKept = false,
  sittingDate = '2026-11-04'
) {
  const plan = buildChamberPlan({ sittingDate, squareSize: 8 })
  const seating = seatChamberPlan(
    plan,
    [...members].sort(compareChamberMembers),
    nominatedMembers,
    buildChamberParties(members),
    isFrontRowKept
  )
  return { plan, seating }
}

function findPlace(seating: ReturnType<typeof seat>['seating'], name: string) {
  return seating.places.find((place) => place.member.name === name)
}

describe('buildChamberParties', () => {
  it('takes the government party from the front bench, then its coalition, then the opposition by size', () => {
    const parties = buildChamberParties([
      buildMember('A', 'Labour Front', { isFrontBench: true }),
      buildMember('B', 'Labour Front', { isFrontBench: true }),
      buildMember('C', 'UMNO', { isFrontBench: true }),
      ...buildMembers('D', "People's Action Party", 3),
      ...buildMembers('E', 'Liberal Socialist Party', 4),
      buildMember('F', ''),
    ])
    expect(parties.governmentKey).toBe('Labour Front')
    expect(parties.coalitionKeys).toEqual(['UMNO'])
    expect(parties.partyBlocks.map((block) => block.key)).toEqual([
      'Labour Front',
      'UMNO',
      'Liberal Socialist Party',
      "People's Action Party",
      'independent',
    ])
  })

  it("puts the Leader of the Opposition's party first among the opposition, whatever its size", () => {
    const parties = buildChamberParties([
      buildMember('A', 'Government', { isFrontBench: true }),
      ...buildMembers('B', 'Larger Party', 3),
      buildMember('C', 'Smaller Party', { isLeaderOfOpposition: true }),
    ])
    expect(parties.partyBlocks.map((block) => block.key)).toEqual([
      'Government',
      'Smaller Party',
      'Larger Party',
    ])
  })
})

describe('seatChamberPlan', () => {
  it('puts the Speaker in the chair and first in the legend', () => {
    const { plan, seating } = seat([
      buildMember('Speaker', 'Government', { isSpeaker: true }),
      buildMember('Minister', 'Government', { isFrontBench: true }),
    ])
    expect(seating.speaker?.name).toBe('Speaker')
    expect(findPlace(seating, 'Speaker')).toBeUndefined()
    expect(seating.legendRows[0].block).toBe(SPEAKER_BLOCK)
    expect(plan.speakerChair).not.toBeNull()
  })

  it("seats the head of government in the middle of the front bench on the Speaker's right", () => {
    const { plan, seating } = seat([
      buildMember('A Minister', 'Government', { isFrontBench: true }),
      buildMember('Z Prime Minister', 'Government', {
        isFrontBench: true,
        isPrimeMinister: true,
      }),
    ])
    const firstRightSeat = plan.seats.find(
      (chamberSeat) => chamberSeat.side === ChamberSide.RIGHT
    )
    expect(findPlace(seating, 'Z Prime Minister')?.seat).toBe(firstRightSeat)
  })

  it('seats the opposition on the front bench opposite, the Leader of the Opposition in its middle', () => {
    const { plan, seating } = seat([
      buildMember('Minister', 'Government', { isFrontBench: true }),
      ...buildMembers('Opposition', 'Opposition Party', 4),
      buildMember('Leader', 'Opposition Party', {
        isLeaderOfOpposition: true,
      }),
    ])
    const firstLeftSeat = plan.seats.find(
      (chamberSeat) => chamberSeat.side === ChamberSide.LEFT
    )
    expect(findPlace(seating, 'Leader')?.seat).toBe(firstLeftSeat)
    const oppositionSeats = seating.places
      .filter((place) => place.block.key === 'Opposition Party')
      .map((place) => place.seat)
    expect(
      oppositionSeats.every(
        (chamberSeat) =>
          chamberSeat.side === ChamberSide.LEFT && chamberSeat.bench === 0
      )
    ).toBe(true)
  })

  it('fills the front bench opposite last with the overflow when the front row is kept', () => {
    const { plan } = seat([])
    const rightCount = plan.seats.filter(
      (chamberSeat) => chamberSeat.side === ChamberSide.RIGHT
    ).length
    const members = buildMembers('Member', 'Government', rightCount + 1)
    const kept = seat(members, [], true).seating
    const shared = seat(members, [], false).seating
    const overflowName = members[rightCount].name
    expect(findPlace(kept, overflowName)?.seat.bench).toBeGreaterThan(0)
    expect(findPlace(shared, overflowName)?.seat.bench).toBe(0)
  })

  it('seats the Nominated Members on the bench furthest from the Table opposite', () => {
    const { plan, seating } = seat(
      [buildMember('Minister', 'Government', { isFrontBench: true })],
      [buildMember('Nominated', '', { nominatedFrom: '2026-11-04' })]
    )
    const place = findPlace(seating, 'Nominated')
    expect(place?.block).toBe(NOMINATED_BLOCK)
    expect(place?.seat.side).toBe(ChamberSide.LEFT)
    expect(place?.seat.bench).toBe(plan.benchCount - 1)
    expect(seating.legendRows[seating.legendRows.length - 1].block.kind).toBe(
      ChamberBlockKind.NOMINATED
    )
  })

  it('lists the members it has no seat for', () => {
    const { plan } = seat([])
    const members = buildMembers('Member', 'Government', plan.seats.length + 1)
    expect(seat(members).seating.unseated).toHaveLength(1)
  })
})
