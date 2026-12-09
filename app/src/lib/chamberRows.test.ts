import {
  buildChamberParties,
  buildChamberRows,
  ChamberBlockKind,
  type ChamberMember,
  EX_OFFICIO_BLOCK,
  NOMINATED_BLOCK,
  SPEAKER_BLOCK,
} from '@/lib/chamberRows'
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

function buildRows(
  members: ChamberMember[],
  nominatedMembers: ChamberMember[] = []
) {
  return buildChamberRows(
    members,
    nominatedMembers,
    buildChamberParties(members)
  )
}

function listRowNames(rows: ReturnType<typeof buildRows>) {
  return rows.map((row) => row.members.map((member) => member.name))
}

describe('buildChamberParties', () => {
  it('takes the government party from the front bench, then its coalition, then the opposition by size', () => {
    const partyBlocks = buildChamberParties([
      buildMember('A', 'Labour Front', { isFrontBench: true }),
      buildMember('B', 'Labour Front', { isFrontBench: true }),
      buildMember('C', 'UMNO', { isFrontBench: true }),
      ...buildMembers('D', "People's Action Party", 3),
      ...buildMembers('E', 'Liberal Socialist Party', 4),
      buildMember('F', ''),
    ])
    expect(partyBlocks.map((block) => block.key)).toEqual([
      'Labour Front',
      'UMNO',
      'Liberal Socialist Party',
      "People's Action Party",
      'independent',
    ])
  })

  it("puts the Leader of the Opposition's party first among the opposition, whatever its size", () => {
    const partyBlocks = buildChamberParties([
      buildMember('A', 'Government', { isFrontBench: true }),
      ...buildMembers('B', 'Larger Party', 3),
      buildMember('C', 'Smaller Party', { isLeaderOfOpposition: true }),
    ])
    expect(partyBlocks.map((block) => block.key)).toEqual([
      'Government',
      'Smaller Party',
      'Larger Party',
    ])
  })
})

describe('buildChamberRows', () => {
  it("counts the Speaker in their party's row, each party in seat order and in name order", () => {
    const rows = buildRows([
      buildMember('Z Minister', 'Government', { isFrontBench: true }),
      buildMember('Speaker', 'Government', { isSpeaker: true }),
      buildMember('A Minister', 'Government', { isFrontBench: true }),
      buildMember('Leader', 'Opposition Party', {
        isLeaderOfOpposition: true,
      }),
      buildMember('Independent', ''),
    ])
    expect(rows.map((row) => row.block.key)).toEqual([
      'Government',
      'Opposition Party',
      'independent',
    ])
    expect(listRowNames(rows)).toEqual([
      ['A Minister', 'Speaker', 'Z Minister'],
      ['Leader'],
      ['Independent'],
    ])
  })

  it('puts a Speaker with no party first, in a row of their own, beside independents too', () => {
    const rows = buildRows([
      buildMember('Speaker', '', { isSpeaker: true }),
      buildMember('Minister', 'Government', { isFrontBench: true }),
      buildMember('Independent', ''),
    ])
    expect(rows.map((row) => row.block)).toEqual([
      SPEAKER_BLOCK,
      rows[1].block,
      rows[2].block,
    ])
    expect(listRowNames(rows)).toEqual([
      ['Speaker'],
      ['Minister'],
      ['Independent'],
    ])
  })

  it('puts the officials and then the Nominated Members last, with the batch the lists miss', () => {
    const rows = buildRows(
      [
        buildMember('Minister', 'Government', { isFrontBench: true }),
        buildMember('Official', '', { isExOfficio: true }),
        buildMember('Listed', '', { isNominatedOnList: true }),
      ],
      [buildMember('Missed', '', { nominatedFrom: '2026-11-04' })]
    )
    expect(rows.map((row) => row.block)).toEqual([
      rows[0].block,
      EX_OFFICIO_BLOCK,
      NOMINATED_BLOCK,
    ])
    expect(rows[0].block.kind).toBe(ChamberBlockKind.PARTY)
    expect(listRowNames(rows).slice(1)).toEqual([
      ['Official'],
      ['Listed', 'Missed'],
    ])
  })

  it('leaves out a row with no members', () => {
    const rows = buildRows([
      buildMember('Minister', 'Government', { isFrontBench: true }),
    ])
    expect(rows.map((row) => row.block.key)).toEqual(['Government'])
  })
})
