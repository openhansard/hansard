import type {
  OpeningSittingData,
  OpeningSittingMemberData,
  OpeningSittingNominatedMemberData,
} from '@/api/sittings/getAllOpeningSittings'
import { OfficeClass } from '@/constants/offices/enums'
import { SPEAKER_BLOCK } from '@/lib/chamberRows'
import {
  buildLegislatureKey,
  buildLegislatureSeating,
  findLegislature,
  findOpeningSitting,
  groupLegislaturesNewestFirst,
  type Legislature,
  listLegislatures,
} from '@/lib/legislatureSeating'
import { describe, expect, it } from 'vitest'

const PARLIAMENT: Legislature = {
  key: 'parliament-14',
  label: '14th Parliament',
  name: 'Parliament 14',
  openingDate: '2020-08-24',
  parliamentNumber: 14,
  assemblyElectionYear: null,
}

const ASSEMBLY: Legislature = {
  key: 'legislative-assembly-1955',
  label: 'Legislative Assembly',
  name: 'Legislative Assembly (1955 to 1959)',
  openingDate: '1955-04-22',
  parliamentNumber: 0,
  assemblyElectionYear: 1955,
}

function buildRow(
  personId: number | null,
  name: string,
  overrides: Partial<OpeningSittingMemberData> = {}
): OpeningSittingMemberData {
  return {
    name: `printed ${name}`,
    constituency: 'Somewhere',
    person_id: personId,
    person_slug: personId === null ? '' : name.toLowerCase(),
    person_name: personId === null ? '' : name,
    party: personId === null ? '' : 'Stored Party',
    offices: [],
    oath_place: null,
    ...overrides,
  }
}

function buildOpeningSitting(
  legislature: Legislature,
  members: OpeningSittingMemberData[],
  nominatedMembers: OpeningSittingNominatedMemberData[] = []
): OpeningSittingData {
  return {
    sitting_date: legislature.openingDate,
    parliament_number: legislature.parliamentNumber,
    legislative_assembly_election_year: legislature.assemblyElectionYear,
    members,
    nominated_members: nominatedMembers,
  }
}

function listPlacedNames(seating: ReturnType<typeof buildLegislatureSeating>) {
  return seating.rooms.map((room) =>
    room.rows.flatMap((row) => row.members.map((member) => member.name)).sort()
  )
}

describe('listLegislatures', () => {
  it('lists the Assemblies by election year, then the Parliaments, leaving out Parliament 0', () => {
    const legislatures = listLegislatures({
      parliaments: [2, 0, 1].map((parliamentNumber) => ({
        parliament_number: parliamentNumber,
        sitting_count: 1,
        report_count: 1,
        text_report_count: 1,
        first_sitting_date: `${1960 + parliamentNumber * 4}-01-01`,
        last_sitting_date: `${1963 + parliamentNumber * 4}-01-01`,
      })),
      legislative_assemblies: [1959, 1955].map((electionYear) => ({
        election_year: electionYear,
        polling_day: `${electionYear}-04-02`,
        first_sitting_date: `${electionYear}-04-22`,
        last_sitting_date: `${electionYear + 4}-03-01`,
        sitting_count: 1,
        report_count: 1,
        text_report_count: 1,
      })),
    })
    expect(legislatures.map((legislature) => legislature.key)).toEqual([
      'legislative-assembly-1955',
      'legislative-assembly-1959',
      'parliament-1',
      'parliament-2',
    ])
    expect(legislatures[0].openingDate).toBe('1955-04-22')
    expect(legislatures[2].assemblyElectionYear).toBeNull()
    expect(legislatures.map((legislature) => legislature.name)).toEqual([
      'Legislative Assembly (1955 to 1959)',
      'Legislative Assembly (1959 to 1963)',
      'Parliament 1',
      'Parliament 2',
    ])
  })
})

describe('buildLegislatureKey', () => {
  it('keys a Parliament by its number and an Assembly by its election year', () => {
    expect(buildLegislatureKey(4, null)).toBe('parliament-4')
    expect(buildLegislatureKey(0, 1955)).toBe('legislative-assembly-1955')
  })
})

describe('findLegislature', () => {
  it('finds the legislature by key, the latest with no key, and none for an unknown key', () => {
    const legislatures = [ASSEMBLY, PARLIAMENT]
    expect(findLegislature(legislatures, 'legislative-assembly-1955')).toBe(
      ASSEMBLY
    )
    expect(findLegislature(legislatures, undefined)).toBe(PARLIAMENT)
    expect(findLegislature(legislatures, 'parliament-99')).toBeUndefined()
  })
})

describe('groupLegislaturesNewestFirst', () => {
  it('lists the Parliaments, then the Assemblies, each newest first', () => {
    const groups = groupLegislaturesNewestFirst([
      ASSEMBLY,
      {
        ...ASSEMBLY,
        key: 'legislative-assembly-1959',
        assemblyElectionYear: 1959,
      },
      { ...PARLIAMENT, key: 'parliament-13', parliamentNumber: 13 },
      PARLIAMENT,
    ])
    expect(
      groups.map((group) => group.map((legislature) => legislature.key))
    ).toEqual([
      ['parliament-14', 'parliament-13'],
      ['legislative-assembly-1959', 'legislative-assembly-1955'],
    ])
  })
})

describe('findOpeningSitting', () => {
  it('finds a Parliament by its number and an Assembly by its election year', () => {
    const openingSittings = [
      buildOpeningSitting(ASSEMBLY, []),
      buildOpeningSitting(
        { ...ASSEMBLY, assemblyElectionYear: 1959, openingDate: '1959-07-01' },
        []
      ),
      buildOpeningSitting(PARLIAMENT, []),
    ]
    expect(findOpeningSitting(openingSittings, ASSEMBLY)?.sitting_date).toBe(
      '1955-04-22'
    )
    expect(findOpeningSitting(openingSittings, PARLIAMENT)?.sitting_date).toBe(
      '2020-08-24'
    )
  })
})

describe('buildLegislatureSeating', () => {
  it('seats each member in the party the list gives for the opening day', () => {
    const seating = buildLegislatureSeating(
      PARLIAMENT,
      buildOpeningSitting(PARLIAMENT, [
        buildRow(1, 'Switched Later', { party: 'First Party' }),
        buildRow(2, 'Stored'),
      ])
    )
    const blockByName = new Map(
      seating.rooms[0].rows.flatMap((row) =>
        row.members.map((member) => [member.name, row.block.key])
      )
    )
    expect(blockByName.get('Switched Later')).toBe('First Party')
    expect(blockByName.get('Stored')).toBe('Stored Party')
  })

  it('puts a Speaker with no party in their own row, and not a Deputy Speaker', () => {
    const seating = buildLegislatureSeating(
      PARLIAMENT,
      buildOpeningSitting(PARLIAMENT, [
        buildRow(1, 'Deputy', {
          offices: [
            {
              office_printed: 'Deputy Speaker',
              office_class: OfficeClass.OTHER,
            },
          ],
        }),
        buildRow(2, 'Chair', {
          party: '',
          offices: [
            { office_printed: 'Speaker', office_class: OfficeClass.OTHER },
          ],
        }),
      ])
    )
    const [speakerRow] = seating.rooms[0].rows
    expect(speakerRow.block).toBe(SPEAKER_BLOCK)
    expect(speakerRow.members.map((member) => member.name)).toEqual(['Chair'])
  })

  it('splits the House by oath place, Parliament House first with the members on no oath list', () => {
    const seating = buildLegislatureSeating(
      PARLIAMENT,
      buildOpeningSitting(PARLIAMENT, [
        buildRow(1, 'Elsewhere', { oath_place: 'The Arts House' }),
        buildRow(2, 'House', { oath_place: 'Parliament House' }),
        buildRow(3, 'Unlisted'),
      ])
    )
    expect(seating.rooms.map((room) => room.heading)).toEqual([
      'At Parliament House',
      'At The Arts House',
    ])
    expect(listPlacedNames(seating)).toEqual([
      ['House', 'Unlisted'],
      ['Elsewhere'],
    ])
  })

  it('draws the earliest batch of Nominated Members missing from the lists, in the first room only', () => {
    const nominated = (
      personId: number,
      name: string,
      firstSitting: string
    ): OpeningSittingNominatedMemberData => ({
      person_id: personId,
      person_slug: name.toLowerCase(),
      person_name: name,
      first_sitting_date: firstSitting,
    })
    const seating = buildLegislatureSeating(
      PARLIAMENT,
      buildOpeningSitting(
        PARLIAMENT,
        [
          buildRow(1, 'Elsewhere', { oath_place: 'The Arts House' }),
          buildRow(2, 'House'),
          buildRow(3, 'Already Seated', {
            constituency: 'Nominated Member',
            party: '',
          }),
        ],
        [
          nominated(3, 'Already Seated', '2020-08-24'),
          nominated(4, 'First Batch', '2020-10-05'),
          nominated(5, 'Also First', '2020-10-05'),
          nominated(6, 'Second Batch', '2021-01-11'),
        ]
      )
    )
    expect(
      seating.rooms
        .flatMap((room) => room.rows)
        .flatMap((row) => row.members)
        .filter((member) => member.nominatedFrom !== null)
        .map((member) => [member.name, member.nominatedFrom])
    ).toEqual([
      ['Also First', '2020-10-05'],
      ['First Batch', '2020-10-05'],
    ])
    expect(listPlacedNames(seating)).toEqual([
      ['Already Seated', 'Also First', 'First Batch', 'House'],
      ['Elsewhere'],
    ])
  })

  it("seats an Assembly's officials as ex officio and its appointed members as Nominated", () => {
    const seating = buildLegislatureSeating(
      ASSEMBLY,
      buildOpeningSitting(ASSEMBLY, [
        buildRow(1, 'Official', {
          constituency: 'ex-officio',
          party: 'Colonial Government',
        }),
        buildRow(2, 'Appointed', {
          constituency: 'Nominated',
          party: 'Non-partisan',
        }),
        buildRow(3, 'Elected', { party: 'Labour Front' }),
      ])
    )
    expect(seating.rooms[0].rows.map((row) => row.block.key)).toEqual([
      'Labour Front',
      'ex-officio',
      'nominated',
    ])
  })
})
