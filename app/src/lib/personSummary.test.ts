import type { PrintedRangeData } from '@/api/offices/getOffices'
import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type { PersonMembershipData } from '@/api/people/getPerson'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import { AttendanceOfficeSource, OfficeClass } from '@/constants/offices/enums'
import { LEGISLATIVE_ASSEMBLIES } from '@/lib/__fixtures__/legislativeAssemblies'
import {
  formatLatestPrintedOffice,
  formatPrintedOfficeAtSitting,
  formatSeatAtSitting,
  getMembershipInParliament,
} from '@/lib/personSummary'
import { describe, expect, it } from 'vitest'

function buildPrintedRange(
  officePrinted: string,
  firstSittingDate: string,
  lastSittingDate: string
): PrintedRangeData {
  return {
    office_printed: officePrinted,
    office_class: OfficeClass.MINISTER,
    ministries: [],
    lanes: [],
    sitting_count: 10,
    first_print: {
      sitting_date: firstSittingDate,
      entry_line_printed: officePrinted,
      source: AttendanceOfficeSource.AFTER_CONSTITUENCY_BRACKET,
      extracted_at: '2026-11-01T00:00:00',
    },
    last_print: {
      sitting_date: lastSittingDate,
      entry_line_printed: officePrinted,
      source: AttendanceOfficeSource.AFTER_CONSTITUENCY_BRACKET,
      extracted_at: '2026-11-01T00:00:00',
    },
    misread: null,
    minutes_titles: [],
  }
}

function buildOfficeMembership(
  parliamentNumber: number,
  ranges: PrintedRangeData[]
): PersonPrintedRangesMembershipData {
  return {
    membership_id: parliamentNumber + 1000,
    parliament_number: parliamentNumber,
    legislative_assembly_election_year: null,
    is_continued_into_parliament_1: false,
    ranges,
  }
}

function buildMembership(
  parliamentNumber: number,
  isMember = true,
  electionYear: number | null = null
): PersonMembershipData {
  return {
    parliament_number: parliamentNumber,
    legislative_assembly_election_year: electionYear,
    party: "People's Action Party",
    party_affiliations: [],
    is_legislative_assembly: false,
    is_member: isMember,
    is_sitting: isMember && parliamentNumber === 15,
    constituencies: ['Ang Mo Kio'],
    first_sitting_date: null,
    last_sitting_date: null,
    present_count: 0,
    absent_count: 0,
    address_count: 0,
  }
}

function buildParliament(
  parliamentNumber: number,
  firstSittingDate: string,
  lastSittingDate: string
): ParliamentData {
  return {
    parliament_number: parliamentNumber,
    sitting_count: 0,
    report_count: 0,
    text_report_count: 0,
    first_sitting_date: firstSittingDate,
    last_sitting_date: lastSittingDate,
  }
}

const PARLIAMENTS = [
  buildParliament(15, '2025-09-05', '2026-11-04'),
  buildParliament(14, '2020-08-24', '2025-04-08'),
]

const SITTING_MEMBERSHIPS = [buildMembership(14), buildMembership(15)]

const PRIME_MINISTER_RANGE = buildPrintedRange(
  'Prime Minister',
  '2020-08-24',
  '2024-05-07'
)

const SENIOR_MINISTER_RANGE = buildPrintedRange(
  'Senior Minister',
  '2024-05-08',
  '2026-11-04'
)

describe('formatLatestPrintedOffice', () => {
  it('reads the office printed at the latest sitting', () => {
    expect(
      formatLatestPrintedOffice(
        SITTING_MEMBERSHIPS,
        [
          buildOfficeMembership(14, [
            PRIME_MINISTER_RANGE,
            buildPrintedRange('Senior Minister', '2024-05-08', '2025-04-08'),
          ]),
          buildOfficeMembership(15, [SENIOR_MINISTER_RANGE]),
        ],
        PARLIAMENTS
      )
    ).toBe('Senior Minister')
  })

  it('keeps the title exactly as printed', () => {
    expect(
      formatLatestPrintedOffice(
        SITTING_MEMBERSHIPS,
        [
          buildOfficeMembership(15, [
            buildPrintedRange('Mr SPEAKER', '2025-09-05', '2026-11-04'),
          ]),
        ],
        PARLIAMENTS
      )
    ).toBe('Mr SPEAKER')
  })

  it('joins distinct titles printed at the latest sitting and drops repeats', () => {
    expect(
      formatLatestPrintedOffice(
        SITTING_MEMBERSHIPS,
        [
          buildOfficeMembership(15, [
            SENIOR_MINISTER_RANGE,
            buildPrintedRange(
              'Coordinating Minister for National Security',
              '2025-09-05',
              '2026-11-04'
            ),
            SENIOR_MINISTER_RANGE,
          ]),
        ],
        PARLIAMENTS
      )
    ).toBe('Senior Minister; Coordinating Minister for National Security')
  })

  it('is empty when no office was printed at the latest sitting', () => {
    expect(
      formatLatestPrintedOffice(
        SITTING_MEMBERSHIPS,
        [buildOfficeMembership(14, [PRIME_MINISTER_RANGE])],
        PARLIAMENTS
      )
    ).toBe('')
  })

  it('is empty for a person who is not a sitting Member', () => {
    expect(
      formatLatestPrintedOffice(
        [buildMembership(14), buildMembership(15, false)],
        [buildOfficeMembership(15, [SENIOR_MINISTER_RANGE])],
        PARLIAMENTS
      )
    ).toBe('')
  })

  it('is empty while the ranges or the Parliaments are missing', () => {
    expect(
      formatLatestPrintedOffice(SITTING_MEMBERSHIPS, [], PARLIAMENTS)
    ).toBe('')
    expect(
      formatLatestPrintedOffice(
        SITTING_MEMBERSHIPS,
        [buildOfficeMembership(15, [SENIOR_MINISTER_RANGE])],
        []
      )
    ).toBe('')
  })
})

describe('getMembershipInParliament', () => {
  it("picks the membership of the sitting's Parliament", () => {
    const membership = buildMembership(15)
    expect(
      getMembershipInParliament(
        [buildMembership(14), membership],
        15,
        '2026-01-12',
        []
      )
    ).toBe(membership)
  })

  it('reads a Legislative Assembly sitting into a membership continued into Parliament 1', () => {
    const membership = { ...buildMembership(1), is_legislative_assembly: true }
    expect(
      getMembershipInParliament(
        [membership, buildMembership(2)],
        0,
        '1964-01-01',
        []
      )
    ).toBe(membership)
  })

  it('reads a 1960 sitting into the 1959 term', () => {
    const term1955 = buildMembership(0, true, 1955)
    const term1959 = buildMembership(0, true, 1959)

    expect(
      getMembershipInParliament(
        [term1955, term1959],
        0,
        '1960-01-05',
        LEGISLATIVE_ASSEMBLIES
      )
    ).toBe(term1959)
  })

  it('prefers the member row of a person who is also a head of state', () => {
    const headOfState = buildMembership(0, false, 1955)
    const member = buildMembership(0, true, 1955)

    expect(
      getMembershipInParliament(
        [headOfState, member],
        0,
        '1955-04-22',
        LEGISLATIVE_ASSEMBLIES
      )
    ).toBe(member)
  })

  it('finds no membership when the person sat in another term', () => {
    expect(
      getMembershipInParliament(
        [buildMembership(0, true, 1955)],
        0,
        '1960-01-05',
        LEGISLATIVE_ASSEMBLIES
      )
    ).toBeUndefined()
  })

  it('is undefined when the person had no membership in that Parliament', () => {
    expect(
      getMembershipInParliament(SITTING_MEMBERSHIPS, 13, '2016-01-15', [])
    ).toBeUndefined()
  })
})

describe('formatPrintedOfficeAtSitting', () => {
  const OFFICE_MEMBERSHIPS = [
    buildOfficeMembership(14, [
      PRIME_MINISTER_RANGE,
      buildPrintedRange('Senior Minister', '2024-05-08', '2025-04-08'),
    ]),
    buildOfficeMembership(15, [SENIOR_MINISTER_RANGE]),
  ]

  it('reads the office printed at that sitting, first and last sittings included', () => {
    expect(formatPrintedOfficeAtSitting(OFFICE_MEMBERSHIPS, '2020-08-24')).toBe(
      'Prime Minister'
    )
    expect(formatPrintedOfficeAtSitting(OFFICE_MEMBERSHIPS, '2024-05-07')).toBe(
      'Prime Minister'
    )
    expect(formatPrintedOfficeAtSitting(OFFICE_MEMBERSHIPS, '2024-05-08')).toBe(
      'Senior Minister'
    )
  })

  it('joins distinct titles printed at that sitting and drops repeats', () => {
    expect(
      formatPrintedOfficeAtSitting(
        [
          buildOfficeMembership(15, [
            SENIOR_MINISTER_RANGE,
            buildPrintedRange(
              'Coordinating Minister for National Security',
              '2025-09-05',
              '2026-11-04'
            ),
            SENIOR_MINISTER_RANGE,
          ]),
        ],
        '2026-01-12'
      )
    ).toBe('Senior Minister; Coordinating Minister for National Security')
  })

  it('is empty when no office was printed at that sitting', () => {
    expect(formatPrintedOfficeAtSitting(OFFICE_MEMBERSHIPS, '2019-01-07')).toBe(
      ''
    )
    expect(formatPrintedOfficeAtSitting([], '2024-05-07')).toBe('')
  })
})

describe('formatSeatAtSitting', () => {
  const twoSeatMembership: PersonMembershipData = {
    ...buildMembership(1),
    constituencies: ['Bukit Panjang', 'Hong Lim'],
  }

  it('shows the seat the attendance list printed, not every seat of the membership', () => {
    expect(formatSeatAtSitting(twoSeatMembership, 'Hong Lim')).toBe('Hong Lim')
  })

  it('shows no seat when the attendance list printed none', () => {
    expect(formatSeatAtSitting(twoSeatMembership, '')).toBe('')
  })

  it("lists the membership's seats when no printed seat is given", () => {
    expect(formatSeatAtSitting(twoSeatMembership, null)).toBe(
      'Bukit Panjang, Hong Lim'
    )
  })

  it('shows no seat without a membership', () => {
    expect(formatSeatAtSitting(undefined, null)).toBe('')
  })
})
