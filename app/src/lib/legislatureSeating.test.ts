import type { MembershipData, PersonData } from '@/api/people/getAllPersons'
import type { SittingData } from '@/api/sittings/getAllSittings'
import type { AttendanceData } from '@/api/sittings/getSitting'
import { OfficeClass } from '@/constants/offices/enums'
import { DatePrecision } from '@/constants/people/enums'
import { SPEAKER_BLOCK } from '@/lib/chamberRows'
import {
  buildLegislatureKey,
  buildLegislatureSeating,
  findLegislature,
  findNextSittingDate,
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
  overrides: Partial<AttendanceData> = {}
): AttendanceData {
  return {
    name: `printed ${name}`,
    is_present: true,
    constituency: 'Somewhere',
    person_id: personId,
    person_slug: personId === null ? '' : name.toLowerCase(),
    person_name: personId === null ? '' : name,
    leave_note: null,
    offices: [],
    oath_place: null,
    ...overrides,
  }
}

function buildMembership(
  legislature: Legislature,
  overrides: Partial<MembershipData> = {}
): MembershipData {
  return {
    parliament_number: legislature.parliamentNumber,
    legislative_assembly_election_year: legislature.assemblyElectionYear,
    party: 'Stored Party',
    party_affiliations: [],
    is_legislative_assembly: legislature.assemblyElectionYear !== null,
    is_member: true,
    is_sitting: true,
    constituencies: ['Somewhere'],
    first_sitting_date: legislature.openingDate,
    last_sitting_date: null,
    ...overrides,
  }
}

function buildPerson(
  personId: number,
  name: string,
  memberships: MembershipData[]
): PersonData {
  return {
    person_id: personId,
    person_slug: name.toLowerCase(),
    canonical_name: name,
    name_variants: [],
    name_spellings: [],
    memberships,
  }
}

function buildAffiliation(party: string, startedOn: string) {
  return {
    party,
    started_on: startedOn,
    started_on_precision: DatePrecision.DAY,
    is_started_on_upper_bound: false,
    event: '',
    source_url: null,
    source_report: null,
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

describe('findNextSittingDate', () => {
  it('takes the first sitting after the opening', () => {
    const sittings = ['2020-09-01', '2020-08-24', '2020-08-31'].map(
      (sittingDate) => ({ sitting_date: sittingDate }) as SittingData
    )
    expect(findNextSittingDate(sittings, '2020-08-24')).toBe('2020-08-31')
    expect(findNextSittingDate(sittings, '2020-09-01')).toBeNull()
  })
})

describe('buildLegislatureSeating', () => {
  it('seats each party by its affiliation on the opening day, else the stored party', () => {
    const seating = buildLegislatureSeating({
      legislature: PARLIAMENT,
      openingAttendance: [buildRow(1, 'Switched Later'), buildRow(2, 'Stored')],
      nextAttendance: [],
      persons: [
        buildPerson(1, 'Switched Later', [
          buildMembership(PARLIAMENT, {
            party_affiliations: [
              buildAffiliation('First Party', '2015-01-01'),
              buildAffiliation('Second Party', '2022-01-01'),
            ],
          }),
        ]),
        buildPerson(2, 'Stored', [buildMembership(PARLIAMENT)]),
      ],
    })
    const blockByName = new Map(
      seating.rooms[0].rows.flatMap((row) =>
        row.members.map((member) => [member.name, row.block.key])
      )
    )
    expect(blockByName.get('Switched Later')).toBe('First Party')
    expect(blockByName.get('Stored')).toBe('Stored Party')
  })

  it('adds a member the next list names once, and only once', () => {
    const seating = buildLegislatureSeating({
      legislature: PARLIAMENT,
      openingAttendance: [buildRow(1, 'Opening')],
      nextAttendance: [
        buildRow(1, 'Opening'),
        buildRow(2, 'Next'),
        buildRow(null, 'Unlinked'),
      ],
      persons: [],
    })
    expect(listPlacedNames(seating)).toEqual([['Next', 'Opening']])
  })

  it('puts a Speaker with no party in their own row, and not a Deputy Speaker', () => {
    const seating = buildLegislatureSeating({
      legislature: PARLIAMENT,
      openingAttendance: [
        buildRow(1, 'Deputy', {
          offices: [
            {
              office_printed: 'Deputy Speaker',
              office_class: OfficeClass.OTHER,
            },
          ],
        }),
        buildRow(2, 'Chair', {
          offices: [
            { office_printed: 'Speaker', office_class: OfficeClass.OTHER },
          ],
        }),
      ],
      nextAttendance: [],
      persons: [],
    })
    const [speakerRow] = seating.rooms[0].rows
    expect(speakerRow.block).toBe(SPEAKER_BLOCK)
    expect(speakerRow.members.map((member) => member.name)).toEqual(['Chair'])
  })

  it('splits the House by oath place, Parliament House first with the members on no oath list', () => {
    const seating = buildLegislatureSeating({
      legislature: PARLIAMENT,
      openingAttendance: [
        buildRow(1, 'Elsewhere', { oath_place: 'The Arts House' }),
        buildRow(2, 'House', { oath_place: 'Parliament House' }),
        buildRow(3, 'Unlisted'),
      ],
      nextAttendance: [],
      persons: [],
    })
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
    const nominated = (personId: number, name: string, firstSitting: string) =>
      buildPerson(personId, name, [
        buildMembership(PARLIAMENT, {
          constituencies: ['Nominated Member'],
          first_sitting_date: firstSitting,
        }),
      ])
    const seating = buildLegislatureSeating({
      legislature: PARLIAMENT,
      openingAttendance: [
        buildRow(1, 'Elsewhere', { oath_place: 'The Arts House' }),
        buildRow(2, 'House'),
        buildRow(3, 'Already Seated', { constituency: 'Nominated Member' }),
      ],
      nextAttendance: [],
      persons: [
        nominated(3, 'Already Seated', '2020-08-24'),
        nominated(4, 'First Batch', '2020-10-05'),
        nominated(5, 'Also First', '2020-10-05'),
        nominated(6, 'Second Batch', '2021-01-11'),
      ],
    })
    expect(seating.nominatedFrom).toBe('2020-10-05')
    expect(seating.nominatedCount).toBe(2)
    expect(listPlacedNames(seating)).toEqual([
      ['Already Seated', 'Also First', 'First Batch', 'House'],
      ['Elsewhere'],
    ])
  })

  it("seats an Assembly's officials as ex officio and its appointed members as Nominated", () => {
    const seating = buildLegislatureSeating({
      legislature: ASSEMBLY,
      openingAttendance: [
        buildRow(1, 'Official', { constituency: 'ex-officio' }),
        buildRow(2, 'Appointed', { constituency: 'Nominated' }),
        buildRow(3, 'Elected'),
      ],
      nextAttendance: [],
      persons: [
        buildPerson(1, 'Official', [
          buildMembership(ASSEMBLY, { party: 'Colonial Government' }),
        ]),
        buildPerson(2, 'Appointed', [
          buildMembership(ASSEMBLY, { party: 'Non-partisan' }),
        ]),
        buildPerson(3, 'Elected', [
          buildMembership(ASSEMBLY, { party: 'Labour Front' }),
        ]),
      ],
    })
    expect(seating.rooms[0].rows.map((row) => row.block.key)).toEqual([
      'Labour Front',
      'ex-officio',
      'nominated',
    ])
  })
})
