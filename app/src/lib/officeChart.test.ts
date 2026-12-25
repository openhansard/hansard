import type { OfficeLaneData, PrintedRangeData } from '@/api/offices/getOffices'
import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import type { PersonMembershipData } from '@/api/people/getPerson'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import {
  AttendanceOfficeSource,
  OfficeClass,
  OfficeMisreadNeighbourSide,
} from '@/constants/offices/enums'
import { NOMINATED_MEMBER_PARTY } from '@/constants/people/constants'
import { DatePrecision, SeatEventKind } from '@/constants/people/enums'
import { LEGISLATIVE_ASSEMBLIES } from '@/lib/__fixtures__/legislativeAssemblies'
import {
  buildOfficeChartBars,
  buildOfficeChartColumns,
  buildOfficeChartLanes,
  buildOfficeChartPartyLanes,
  fitOfficeChartLabels,
  formatOfficeChartMisreadNote,
  formatOfficeChartNote,
  formatOfficeChartParliament,
  getOfficeChartBarSpan,
  getOfficeChartColumnKey,
  getOfficeChartMergedText,
  getOfficeChartPercent,
  getOfficeChartRangeText,
  getOfficeChartSeatBarSpans,
  getOfficeChartSeatText,
  mergeOfficeChartBarSpans,
  OfficeChartLabelAlign,
} from '@/lib/officeChart'
import type { SeatEvent, SeatNote } from '@/types/people/interfaces'
import { describe, expect, it } from 'vitest'

const LAW = 'Law'
const HOME_AFFAIRS = 'Home Affairs'
const LAW_SLUG = 'law'
const HOME_AFFAIRS_SLUG = 'home-affairs'

function buildPrintedRange(
  officePrinted: string,
  firstSittingDate: string,
  lastSittingDate: string,
  lanes: OfficeLaneData[],
  sittingCount = 10
): PrintedRangeData {
  return {
    office_printed: officePrinted,
    office_class: OfficeClass.MINISTER,
    ministries: [],
    lanes,
    sitting_count: sittingCount,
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

function buildMembership(
  parliamentNumber: number,
  ranges: PrintedRangeData[],
  electionYear: number | null = null
): PersonPrintedRangesMembershipData {
  return {
    membership_id: parliamentNumber + 1000,
    parliament_number: parliamentNumber,
    legislative_assembly_election_year: electionYear,
    is_continued_into_parliament_1: false,
    ranges,
  }
}

function buildPersonMembership(
  parliamentNumber: number,
  party: string,
  constituencies: string[],
  isMember = true,
  electionYear: number | null = null
): PersonMembershipData {
  return {
    parliament_number: parliamentNumber,
    legislative_assembly_election_year: electionYear,
    party,
    party_affiliations: [],
    is_legislative_assembly: false,
    is_member: isMember,
    is_sitting: false,
    constituencies,
    first_sitting_date: null,
    last_sitting_date: null,
    present_count: 0,
    absent_count: 0,
    address_count: 0,
  }
}

function buildSeatNote(...events: [SeatEventKind, string][]): SeatNote {
  return {
    parliamentNumber: 0,
    legislativeAssemblyElectionYear: null,
    events: events.map(([kind, date]) => ({
      kind,
      date,
      status: 'seat vacant',
      event: 'Left the seat.',
      source: { reportSlug: 'speaker-1' },
    })),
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

function buildColumnKeys(...parliamentNumbers: number[]): string[] {
  return parliamentNumbers.map((parliamentNumber) =>
    getOfficeChartColumnKey(parliamentNumber, null)
  )
}

const PARLIAMENTS = [
  buildParliament(5, '1981-02-03', '1984-11-20'),
  buildParliament(0, '1955-04-22', '1965-06-16'),
  buildParliament(6, '1985-02-25', '1988-08-12'),
  buildParliament(7, '1989-01-09', '1991-07-29'),
  buildParliament(8, '1992-01-06', '1996-12-11'),
  buildParliament(9, '1997-05-26', '2001-08-16'),
]

const MINISTER_OF_STATE_RANGE = buildPrintedRange(
  'Minister of State, Ministry of Law and Ministry of Home Affairs',
  '1981-02-03',
  '1983-05-31',
  [
    { name: LAW, role: 'Minister of State', slug: LAW_SLUG },
    { name: HOME_AFFAIRS, role: 'Minister of State', slug: HOME_AFFAIRS_SLUG },
  ]
)

const SECOND_MINISTER_RANGE = buildPrintedRange(
  'Minister for Home Affairs and Second Minister for Law',
  '1985-02-25',
  '1988-08-12',
  [
    { name: HOME_AFFAIRS, role: 'Minister', slug: HOME_AFFAIRS_SLUG },
    { name: LAW, role: 'Second Minister', slug: LAW_SLUG },
  ]
)

const SPEAKER_RANGE = buildPrintedRange(
  'Mr SPEAKER',
  '1983-06-01',
  '1983-06-01',
  [{ name: 'Speaker', role: '', slug: 'speaker' }]
)

describe('buildOfficeChartLanes', () => {
  it('orders lanes by first appearance and puts a title under each of its ministries', () => {
    const lanes = buildOfficeChartLanes([
      buildMembership(6, [SECOND_MINISTER_RANGE]),
      buildMembership(5, [MINISTER_OF_STATE_RANGE]),
    ])

    expect(lanes.map((lane) => lane.name)).toEqual([LAW, HOME_AFFAIRS])
    expect(lanes[0].rows.map((row) => row.role)).toEqual([
      'Minister of State',
      'Second Minister',
    ])
    expect(lanes[1].rows.map((row) => row.role)).toEqual([
      'Minister of State',
      'Minister',
    ])
    expect(lanes[1].rows[1].ranges[0]).toEqual({
      range: SECOND_MINISTER_RANGE,
      parliamentNumber: 6,
      legislativeAssemblyElectionYear: null,
    })
  })

  it('puts the row with no role first in its lane', () => {
    const lanes = buildOfficeChartLanes([
      buildMembership(5, [
        buildPrintedRange('Minister for Law', '1981-02-03', '1981-03-01', [
          { name: LAW, role: 'Minister', slug: LAW_SLUG },
        ]),
        buildPrintedRange('Law', '1981-04-01', '1981-05-01', [
          { name: LAW, role: '', slug: LAW_SLUG },
        ]),
      ]),
    ])

    expect(lanes[0].rows.map((row) => row.role)).toEqual(['', 'Minister'])
  })

  it('links each lane to the page that lists its ranges', () => {
    const lanes = buildOfficeChartLanes([
      buildMembership(6, [SECOND_MINISTER_RANGE]),
      buildMembership(5, [MINISTER_OF_STATE_RANGE]),
    ])

    expect(lanes.map((lane) => lane.slug)).toEqual([
      LAW_SLUG,
      HOME_AFFAIRS_SLUG,
    ])
  })

  it('leaves a lane unlinked when its ranges sit on different pages', () => {
    const lanes = buildOfficeChartLanes([
      buildMembership(7, [
        buildPrintedRange(
          'Minister for Communications and Information',
          '1989-01-09',
          '1990-06-30',
          [
            {
              name: 'Communications and Information',
              role: 'Minister',
              slug: 'transport',
            },
          ]
        ),
        buildPrintedRange(
          'Minister for Communications and Information',
          '1990-07-01',
          '1991-07-29',
          [
            {
              name: 'Communications and Information',
              role: 'Minister',
              slug: 'digital-development-and-information',
            },
          ]
        ),
      ]),
    ])

    expect(lanes[0].slug).toBeNull()
  })
})

describe('buildOfficeChartColumns', () => {
  it('runs from the first to the last Parliament with an office or another record', () => {
    const columns = buildOfficeChartColumns(
      [buildMembership(6, [SECOND_MINISTER_RANGE])],
      buildColumnKeys(8),
      PARLIAMENTS,
      []
    )

    expect(columns.map((column) => column.parliamentNumber)).toEqual([6, 7, 8])
  })

  it('widens the end columns to take a range printed outside them', () => {
    const columns = buildOfficeChartColumns(
      [
        buildMembership(5, [
          buildPrintedRange('Minister for Law', '1981-01-20', '1985-01-10', []),
        ]),
      ],
      [],
      PARLIAMENTS,
      []
    )

    expect(columns).toEqual([
      {
        parliamentNumber: 5,
        legislativeAssemblyElectionYear: null,
        firstDay: Date.UTC(1981, 0, 20),
        lastDay: Date.UTC(1985, 0, 10),
      },
    ])
  })
})

describe('buildOfficeChartColumns with Assembly terms', () => {
  const ASSEMBLY_ERA_PARLIAMENTS = [
    buildParliament(0, '1955-04-22', '1965-06-16'),
    buildParliament(1, '1965-12-08', '1968-01-24'),
    buildParliament(2, '1968-05-06', '1972-06-02'),
  ]

  function buildTermColumnKeys(
    electionYears: number[],
    parliamentNumbers: number[]
  ): string[] {
    return [
      ...electionYears.map((electionYear) =>
        getOfficeChartColumnKey(0, electionYear)
      ),
      ...buildColumnKeys(...parliamentNumbers),
    ]
  }

  it('gives a 1955 member who sat on to Parliament 1 four columns in date order', () => {
    const columns = buildOfficeChartColumns(
      [],
      buildTermColumnKeys([1955, 1959, 1963], [1]),
      ASSEMBLY_ERA_PARLIAMENTS,
      LEGISLATIVE_ASSEMBLIES
    )

    expect(
      columns.map((column) => [
        column.parliamentNumber,
        column.legislativeAssemblyElectionYear,
      ])
    ).toEqual([
      [0, 1955],
      [0, 1959],
      [0, 1963],
      [1, null],
    ])
    expect(columns[3].lastDay).toBe(Date.UTC(1968, 0, 24))
  })

  it('fills in a term the record skips between two it touches', () => {
    const columns = buildOfficeChartColumns(
      [],
      buildTermColumnKeys([1955, 1963], []),
      ASSEMBLY_ERA_PARLIAMENTS,
      LEGISLATIVE_ASSEMBLIES
    )

    expect(
      columns.map((column) => column.legislativeAssemblyElectionYear)
    ).toEqual([1955, 1959, 1963])
  })

  it('starts at Parliament 1 for a person first stored there', () => {
    const columns = buildOfficeChartColumns(
      [],
      buildTermColumnKeys([], [1, 2]),
      ASSEMBLY_ERA_PARLIAMENTS,
      LEGISLATIVE_ASSEMBLIES
    )

    expect(columns.map((column) => column.parliamentNumber)).toEqual([1, 2])
  })

  it('stretches the end columns to a range printed in a term', () => {
    const columns = buildOfficeChartColumns(
      [
        buildMembership(
          0,
          [buildPrintedRange('Minister', '1960-02-01', '1961-02-01', [])],
          1959
        ),
      ],
      [],
      ASSEMBLY_ERA_PARLIAMENTS,
      LEGISLATIVE_ASSEMBLIES
    )

    expect(columns).toHaveLength(1)
    expect(columns[0].legislativeAssemblyElectionYear).toBe(1959)
    expect(columns[0].firstDay).toBe(Date.UTC(1959, 6, 1))
    expect(columns[0].lastDay).toBe(Date.UTC(1963, 7, 1))
  })

  it('keeps one whole Assembly column when no terms are given', () => {
    const columns = buildOfficeChartColumns(
      [],
      buildColumnKeys(0),
      ASSEMBLY_ERA_PARLIAMENTS,
      []
    )

    expect(
      columns.map((column) => [
        column.parliamentNumber,
        column.legislativeAssemblyElectionYear,
      ])
    ).toEqual([[0, null]])
  })
})

describe('buildOfficeChartPartyLanes', () => {
  const columns = [6, 7, 8, 9].map((parliamentNumber) => ({
    parliamentNumber,
    legislativeAssemblyElectionYear: null,
    firstDay: 0,
    lastDay: 0,
  }))

  it('gives each party a lane and each seat a row, joining back-to-back Parliaments', () => {
    const angMoKioEighth = buildPersonMembership(8, 'PAP', ['Ang Mo Kio'])
    const teckGhee = buildPersonMembership(6, 'PAP', ['Teck Ghee'])
    const angMoKioSeventh = buildPersonMembership(7, 'PAP', ['Ang Mo Kio'])
    const lanes = buildOfficeChartPartyLanes(
      [angMoKioEighth, teckGhee, angMoKioSeventh],
      columns,
      new Map()
    )

    expect(lanes).toEqual([
      {
        party: 'PAP',
        isMember: true,
        notes: [],
        seatRows: [
          {
            constituencies: ['Teck Ghee'],
            isPrinted: true,
            spans: [
              {
                firstIndex: 0,
                lastIndex: 0,
                memberships: [teckGhee],
                seatEvents: [],
              },
            ],
          },
          {
            constituencies: ['Ang Mo Kio'],
            isPrinted: true,
            spans: [
              {
                firstIndex: 1,
                lastIndex: 2,
                memberships: [angMoKioSeventh, angMoKioEighth],
                seatEvents: [],
              },
            ],
          },
        ],
      },
    ])
  })

  it('splits a seat held again after a gap and keeps a later return in its first lane', () => {
    const lanes = buildOfficeChartPartyLanes(
      [
        buildPersonMembership(6, 'SDP', ['Potong Pasir']),
        buildPersonMembership(7, 'SPP', ['Potong Pasir']),
        buildPersonMembership(9, 'SDP', ['Potong Pasir']),
      ],
      columns,
      new Map()
    )

    expect(lanes.map((lane) => lane.party)).toEqual(['SDP', 'SPP'])
    expect(
      lanes[0].seatRows[0].spans.map(({ firstIndex, lastIndex }) => [
        firstIndex,
        lastIndex,
      ])
    ).toEqual([
      [0, 0],
      [3, 3],
    ])
  })

  it('gives a membership that is not a member its own lane', () => {
    const lanes = buildOfficeChartPartyLanes(
      [
        buildPersonMembership(6, 'SPP', ['Potong Pasir']),
        buildPersonMembership(7, 'SPP', ['Bishan-Toa Payoh'], false),
      ],
      columns,
      new Map()
    )

    expect(lanes.map((lane) => lane.isMember)).toEqual([true, false])
  })

  it('draws a seat held in the 1963 term and Parliament 1 as one span', () => {
    const termColumns = [
      { parliamentNumber: 0, legislativeAssemblyElectionYear: 1955 },
      { parliamentNumber: 0, legislativeAssemblyElectionYear: 1959 },
      { parliamentNumber: 0, legislativeAssemblyElectionYear: 1963 },
      { parliamentNumber: 1, legislativeAssemblyElectionYear: null },
    ].map((column) => ({ ...column, firstDay: 0, lastDay: 0 }))
    const term1963 = buildPersonMembership(
      0,
      'PAP',
      ['Tanjong Pagar'],
      true,
      1963
    )
    const parliament1 = buildPersonMembership(1, 'PAP', ['Tanjong Pagar'])
    const lanes = buildOfficeChartPartyLanes(
      [parliament1, term1963],
      termColumns,
      new Map()
    )

    expect(lanes[0].seatRows[0].spans).toEqual([
      {
        firstIndex: 2,
        lastIndex: 3,
        memberships: [term1963, parliament1],
        seatEvents: [],
      },
    ])
  })

  it('keeps each term of one party in its own column', () => {
    const termColumns = [1955, 1959].map((legislativeAssemblyElectionYear) => ({
      parliamentNumber: 0,
      legislativeAssemblyElectionYear,
      firstDay: 0,
      lastDay: 0,
    }))
    const term1955 = buildPersonMembership(0, 'PAP', [], true, 1955)
    const term1959 = buildPersonMembership(0, 'PAP', [], true, 1959)
    const [lane] = buildOfficeChartPartyLanes(
      [term1959, term1955],
      termColumns,
      new Map()
    )

    expect(
      lane.seatRows[0].spans.map(({ firstIndex, lastIndex }) => [
        firstIndex,
        lastIndex,
      ])
    ).toEqual([[0, 1]])
  })

  it('leaves out a seat that repeats the party and lists each party note once', () => {
    const memberships = [
      buildPersonMembership(6, 'Nominated Member of Parliament', [
        'Nominated Member',
      ]),
      buildPersonMembership(7, 'Nominated Member of Parliament', [
        'Nominated Member',
      ]),
    ]
    const note = { number: 1, partyAffiliations: [] }
    const lanes = buildOfficeChartPartyLanes(
      memberships,
      columns,
      new Map(memberships.map((membership) => [membership, note]))
    )

    expect(lanes[0].seatRows[0].isPrinted).toBe(false)
    expect(lanes[0].notes).toEqual([note])
  })
})

describe('getOfficeChartSeatBarSpans', () => {
  // 100 days a column, so a date's share of its column is its day number
  const columns = [
    {
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: 1963,
      firstDay: Date.parse('1970-01-01'),
      lastDay: Date.parse('1970-04-11'),
    },
    {
      parliamentNumber: 1,
      legislativeAssemblyElectionYear: null,
      firstDay: Date.parse('1971-01-01'),
      lastDay: Date.parse('1971-04-11'),
    },
    {
      parliamentNumber: 2,
      legislativeAssemblyElectionYear: null,
      firstDay: Date.parse('1972-01-01'),
      lastDay: Date.parse('1972-04-10'),
    },
    {
      parliamentNumber: 3,
      legislativeAssemblyElectionYear: null,
      firstDay: Date.parse('1973-01-01'),
      lastDay: Date.parse('1973-04-11'),
    },
  ]
  const first = buildPersonMembership(1, 'PAP', ['Anson'])
  const second = buildPersonMembership(2, 'PAP', ['Anson'])
  const third = buildPersonMembership(3, 'PAP', ['Anson'])

  function getSeatBarSpans(
    memberships: PersonMembershipData[],
    seatNotes: [PersonMembershipData, SeatNote][],
    trackWidth = 0
  ) {
    return buildOfficeChartPartyLanes(
      memberships,
      columns,
      new Map(),
      new Map(seatNotes)
    ).map((lane) =>
      lane.seatRows.map((row) =>
        row.spans.map((span) =>
          getOfficeChartSeatBarSpans(columns, span, trackWidth)
        )
      )
    )
  }

  it('fills whole columns for a run with no seat note', () => {
    expect(getSeatBarSpans([first, second], [])).toEqual([
      [[[{ left: 25, width: 50 }]]],
    ])
  })

  it('ends the bar of a run on the day the seat fell vacant', () => {
    expect(
      getSeatBarSpans(
        [first, second],
        [[second, buildSeatNote([SeatEventKind.VACATED, '1972-02-20'])]]
      )
    ).toEqual([[[[{ left: 25, width: 37.5 }]]]])
  })

  it('starts the bar on the day the member was elected', () => {
    expect(
      getSeatBarSpans(
        [first, second],
        [[first, buildSeatNote([SeatEventKind.ENTERED, '1971-02-20'])]]
      )
    ).toEqual([[[[{ left: 37.5, width: 37.5 }]]]])
  })

  it('takes both dates of a run from the notes of its first and last Parliaments', () => {
    expect(
      getSeatBarSpans(
        [first, second],
        [
          [first, buildSeatNote([SeatEventKind.ENTERED, '1971-02-20'])],
          [second, buildSeatNote([SeatEventKind.VACATED, '1972-02-20'])],
        ]
      )
    ).toEqual([[[[{ left: 37.5, width: 25 }]]]])
  })

  it('leaves a gap in a run where the member resigned and won the seat back', () => {
    expect(
      getSeatBarSpans(
        [first, second, third],
        [
          [
            second,
            buildSeatNote(
              [SeatEventKind.VACATED, '1972-01-26'],
              [SeatEventKind.ENTERED, '1972-02-20']
            ),
          ],
        ]
      )
    ).toEqual([
      [
        [
          [
            { left: 25, width: 31.25 },
            { left: 62.5, width: 37.5 },
          ],
        ],
      ],
    ])
  })

  it('draws a gap of a few days 2 px wide', () => {
    const [[[[earlier, later]]]] = getSeatBarSpans(
      [second],
      [
        [
          second,
          buildSeatNote(
            [SeatEventKind.VACATED, '1972-02-20'],
            [SeatEventKind.ENTERED, '1972-02-21']
          ),
        ],
      ],
      400
    )

    expect(later.left - (earlier.left + earlier.width)).toBeCloseTo(0.5)
    expect(later.left + later.width).toBeCloseTo(75)
  })

  it('starts a new bar in the next Parliament when the seat was vacant between them', () => {
    expect(
      getSeatBarSpans(
        [first, second],
        [[first, buildSeatNote([SeatEventKind.VACATED, '1971-02-20'])]]
      )
    ).toEqual([[[[{ left: 25, width: 12.5 }], [{ left: 50, width: 25 }]]]])
    expect(
      getSeatBarSpans(
        [first, second],
        [[second, buildSeatNote([SeatEventKind.ENTERED, '1972-02-20'])]]
      )
    ).toEqual([[[[{ left: 25, width: 25 }], [{ left: 62.5, width: 12.5 }]]]])
  })

  it('places a note in its Assembly term', () => {
    const term1963 = buildPersonMembership(0, 'PAP', ['Anson'], true, 1963)

    expect(
      getSeatBarSpans(
        [term1963, first],
        [[term1963, buildSeatNote([SeatEventKind.ENTERED, '1970-02-20'])]]
      )
    ).toEqual([[[[{ left: 12.5, width: 37.5 }]]]])
  })

  it('fills the column for a member elected before its first sitting', () => {
    expect(
      getSeatBarSpans(
        [first],
        [[first, buildSeatNote([SeatEventKind.ENTERED, '1970-07-10'])]]
      )
    ).toEqual([[[[{ left: 25, width: 25 }]]]])
  })

  it('keeps the whole column of the office a member left the seat for', () => {
    const president = buildPersonMembership(2, 'Non-partisan', [], false)

    expect(
      getSeatBarSpans(
        [second, president],
        [[second, buildSeatNote([SeatEventKind.VACATED, '1972-02-20'])]]
      )
    ).toEqual([[[[{ left: 50, width: 12.5 }]]], [[[{ left: 50, width: 25 }]]]])
  })

  function buildNominatedMembership(
    parliamentNumber: number,
    firstSittingDate: string,
    lastSittingDate: string
  ): PersonMembershipData {
    return {
      ...buildPersonMembership(parliamentNumber, NOMINATED_MEMBER_PARTY, [
        'Nominated Member',
      ]),
      first_sitting_date: firstSittingDate,
      last_sitting_date: lastSittingDate,
    }
  }

  const nominatedFirst = buildNominatedMembership(1, '1971-01-26', '1971-03-17')

  it('runs a Nominated Member from their first sitting to their last', () => {
    expect(getSeatBarSpans([nominatedFirst], [])).toEqual([
      [[[{ left: 31.25, width: 12.5 }]]],
    ])
  })

  it('draws a Nominated Member a new bar for the next Parliament', () => {
    const nominatedSecond = buildNominatedMembership(
      2,
      '1972-02-20',
      '1972-04-10'
    )

    expect(getSeatBarSpans([nominatedFirst, nominatedSecond], [])).toEqual([
      [[[{ left: 31.25, width: 12.5 }], [{ left: 62.5, width: 12.5 }]]],
    ])
  })

  it('takes a date of a Nominated Member from a seat note over a sitting', () => {
    expect(
      getSeatBarSpans(
        [nominatedFirst],
        [[nominatedFirst, buildSeatNote([SeatEventKind.VACATED, '1971-02-20'])]]
      )
    ).toEqual([[[[{ left: 31.25, width: 6.25 }]]]])
  })

  it('fills the column of a Nominated Member while the columns have no days', () => {
    const [lane] = buildOfficeChartPartyLanes(
      [nominatedFirst],
      columns,
      new Map()
    )
    const loadingColumns = columns.map((column) => ({
      ...column,
      firstDay: 0,
      lastDay: 0,
    }))

    expect(
      getOfficeChartSeatBarSpans(loadingColumns, lane.seatRows[0].spans[0], 0)
    ).toEqual([{ left: 25, width: 25 }])
  })
})

describe('getOfficeChartPercent', () => {
  const columns = buildOfficeChartColumns(
    [buildMembership(5, [MINISTER_OF_STATE_RANGE])],
    buildColumnKeys(6),
    PARLIAMENTS,
    []
  )

  it('places a date inside its own Parliament column', () => {
    expect(getOfficeChartPercent(columns, '1981-02-03')).toBe(0)
    expect(getOfficeChartPercent(columns, '1984-11-20')).toBe(50)
    expect(getOfficeChartPercent(columns, '1988-08-12')).toBe(100)
  })

  it('places a date between two Parliaments at the start of the next', () => {
    expect(getOfficeChartPercent(columns, '1985-01-01')).toBe(50)
  })

  it('gives a bar its left edge and width', () => {
    expect(getOfficeChartBarSpan(columns, SECOND_MINISTER_RANGE)).toEqual({
      left: 50,
      width: 50,
    })
  })
})

describe('mergeOfficeChartBarSpans', () => {
  it('joins a one-sitting bar drawn within 2 px of the one before', () => {
    expect(
      mergeOfficeChartBarSpans(
        [
          { left: 1.875, width: 0 },
          { left: 9.625, width: 0 },
        ],
        80
      )
    ).toEqual([[0, 1]])
  })

  it('keeps a one-sitting bar 2 px clear of the one before apart', () => {
    expect(
      mergeOfficeChartBarSpans(
        [
          { left: 0, width: 0 },
          { left: 2.5, width: 0 },
        ],
        400
      )
    ).toEqual([[0], [1]])
  })

  it('keeps a range that carries on into the next Parliament apart from the one before', () => {
    expect(
      mergeOfficeChartBarSpans(
        [
          { left: 0, width: 50 },
          { left: 50, width: 50 },
        ],
        400
      )
    ).toEqual([[0], [1]])
  })

  it('joins a short bar that touches a long bar before it', () => {
    expect(
      mergeOfficeChartBarSpans(
        [
          { left: 0, width: 10 },
          { left: 10.2, width: 0 },
        ],
        400
      )
    ).toEqual([[0, 1]])
  })

  it('lets a group drawn wider than its dates take a long bar after it', () => {
    expect(
      mergeOfficeChartBarSpans(
        [
          { left: 0, width: 0 },
          { left: 1, width: 48 },
          { left: 50, width: 50 },
        ],
        400
      )
    ).toEqual([[0, 1], [2]])
  })

  it('draws each bar on its own before the track is measured', () => {
    expect(
      mergeOfficeChartBarSpans(
        [
          { left: 0, width: 0 },
          { left: 0, width: 0 },
        ],
        0
      )
    ).toEqual([[0], [1]])
  })
})

describe('buildOfficeChartBars', () => {
  const ASSEMBLY = [buildParliament(0, '1955-04-22', '1965-06-16')]

  it('joins two one-sitting printings across a break too small to see', () => {
    const chartRanges = [
      buildPrintedRange(
        'Chief Secretary (Acting)',
        '1955-06-29',
        '1955-06-29',
        [],
        1
      ),
      buildPrintedRange(
        'Chief Secretary (Acting)',
        '1956-04-12',
        '1956-04-12',
        [],
        1
      ),
    ].map((range) => ({
      range,
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: null,
    }))
    const columns = buildOfficeChartColumns(
      [
        buildMembership(
          0,
          chartRanges.map((chartRange) => chartRange.range)
        ),
      ],
      buildColumnKeys(0),
      ASSEMBLY,
      []
    )
    const firstLeft = getOfficeChartPercent(columns, '1955-06-29')
    const lastLeft = getOfficeChartPercent(columns, '1956-04-12')

    for (const trackWidth of [56, 80]) {
      const [bar, ...rest] = buildOfficeChartBars(
        columns,
        chartRanges,
        trackWidth
      )
      expect(rest).toEqual([])
      expect(bar.chartRanges).toEqual(chartRanges)
      expect(bar.span.left).toBe(firstLeft)
      expect(bar.span.width).toBeCloseTo(lastLeft - firstLeft)
    }
  })

  it('draws a bar that stands alone on its own dates', () => {
    const chartRanges = [
      buildPrintedRange('Prime Minister', '1959-07-01', '1962-07-01', []),
      buildPrintedRange('Prime Minister', '1962-07-02', '1965-06-16', []),
    ].map((range) => ({
      range,
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: null,
    }))
    const columns = buildOfficeChartColumns(
      [
        buildMembership(
          0,
          chartRanges.map((chartRange) => chartRange.range)
        ),
      ],
      buildColumnKeys(0),
      ASSEMBLY,
      []
    )

    expect(buildOfficeChartBars(columns, chartRanges, 400)).toEqual(
      chartRanges.map((chartRange) => ({
        span: getOfficeChartBarSpan(columns, chartRange.range),
        chartRanges: [chartRange],
      }))
    )
  })
})

describe('getOfficeChartMergedText', () => {
  const LEADER = 'Deputy Prime Minister and Leader of the House'
  const MINSTER = 'Deputy Prime Minster and Leader of the House'
  const DEVELOPMENT =
    'Deputy Prime Minister, Minister for National Development and Leader of the House'
  const DEVELOPMENT_COMMA =
    'Deputy Prime Minister, Minister for National Development, and Leader of the House'
  const MISREAD = {
    neighbour_office_printed: LEADER,
    neighbour_side: OfficeMisreadNeighbourSide.BOTH,
  }

  it('lists each title once with each of its runs, without the misread sentence', () => {
    const ranges: PrintedRangeData[] = [
      buildPrintedRange(
        'Deputy Prime Minister',
        '1959-07-01',
        '1959-07-01',
        [],
        1
      ),
      buildPrintedRange(LEADER, '1959-07-15', '1960-06-01', [], 31),
      buildPrintedRange(DEVELOPMENT, '1960-07-20', '1960-08-04', [], 3),
      buildPrintedRange(DEVELOPMENT_COMMA, '1960-08-05', '1960-08-05', [], 1),
      buildPrintedRange(DEVELOPMENT, '1960-08-08', '1960-08-11', [], 4),
      buildPrintedRange(LEADER, '1960-09-21', '1963-07-24', [], 101),
      {
        ...buildPrintedRange(MINSTER, '1963-07-25', '1963-07-25', [], 1),
        misread: MISREAD,
      },
      buildPrintedRange(LEADER, '1963-07-26', '1963-07-26', [], 1),
      {
        ...buildPrintedRange(MINSTER, '1963-07-29', '1963-07-30', [], 2),
        misread: MISREAD,
      },
    ]

    expect(
      getOfficeChartMergedText(
        ranges.map((range) => ({
          range,
          parliamentNumber: 0,
          legislativeAssemblyElectionYear: null,
        }))
      )
    ).toEqual({
      label: `Office titles: Deputy Prime Minister; ${LEADER}; ${DEVELOPMENT}; ${DEVELOPMENT_COMMA}; ${MINSTER}; 1 July 1959 to 30 July 1963`,
      parliaments: 'Legislative Assembly',
      printings: [
        { title: 'Deputy Prime Minister', lines: ['1 July 1959, 1 sitting'] },
        {
          title: LEADER,
          lines: [
            '15 July 1959 to 1 June 1960, 31 sittings',
            '21 September 1960 to 24 July 1963, 101 sittings',
            '26 July 1963, 1 sitting',
          ],
        },
        {
          title: DEVELOPMENT,
          lines: [
            '20 July 1960 to 4 August 1960, 3 sittings',
            '8 August 1960 to 11 August 1960, 4 sittings',
          ],
        },
        { title: DEVELOPMENT_COMMA, lines: ['5 August 1960, 1 sitting'] },
        {
          title: MINSTER,
          lines: [
            '25 July 1963, 1 sitting',
            '29 July 1963 to 30 July 1963, 2 sittings',
          ],
        },
      ],
      note: "Titles differ: Each one appears as Parliament's website prints it. This site does not correct misspelt titles.",
    })
  })

  it('lists the runs of one title across a break, with no note', () => {
    const chartRanges = [
      {
        range: buildPrintedRange(
          'Chief Secretary (Acting)',
          '1955-06-29',
          '1955-06-29',
          [],
          1
        ),
        parliamentNumber: 0,
        legislativeAssemblyElectionYear: null,
      },
      {
        range: buildPrintedRange(
          'Chief Secretary (Acting)',
          '1956-04-12',
          '1956-04-12',
          [],
          1
        ),
        parliamentNumber: 0,
        legislativeAssemblyElectionYear: null,
      },
    ]

    expect(getOfficeChartMergedText(chartRanges)).toEqual({
      label:
        'Office titles: Chief Secretary (Acting); 29 June 1955 to 12 April 1956',
      parliaments: 'Legislative Assembly',
      printings: [
        {
          title: 'Chief Secretary (Acting)',
          lines: ['29 June 1955, 1 sitting', '12 April 1956, 1 sitting'],
        },
      ],
      note: '',
    })
  })

  it('ends the label on the latest sitting of any run', () => {
    const chartRanges = [
      buildPrintedRange('Speaker', '1960-01-01', '1960-03-01', []),
      buildPrintedRange('Mr Speaker', '1960-02-01', '1960-02-01', []),
    ].map((range) => ({
      range,
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: null,
    }))

    expect(getOfficeChartMergedText(chartRanges).label).toBe(
      'Office titles: Speaker; Mr Speaker; 1 January 1960 to 1 March 1960'
    )
  })

  it('adds up the minutes sittings of a title across its runs', () => {
    const chartRanges = [
      {
        ...buildPrintedRange(LEADER, '1960-01-01', '1960-01-10', [], 4),
        minutes_titles: [{ office_printed: 'Leader', sitting_count: 1 }],
      },
      {
        ...buildPrintedRange(LEADER, '1960-02-01', '1960-02-10', [], 6),
        minutes_titles: [{ office_printed: 'Leader', sitting_count: 2 }],
      },
    ].map((range) => ({
      range,
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: null,
    }))

    expect(getOfficeChartMergedText(chartRanges).printings).toEqual([
      {
        title: LEADER,
        lines: [
          '1 January 1960 to 10 January 1960, 4 sittings',
          '1 February 1960 to 10 February 1960, 6 sittings',
          "Title differs in minutes: Parliament's debate record and its sitting minutes disagree on this office title. This site shows the debate record's title without correcting either record.",
          'The minutes list "Leader" for 3 of these 10 sittings.',
        ],
      },
    ])
  })

  it('names the minutes once when two titles have minutes', () => {
    const chartRanges = [
      {
        ...buildPrintedRange(LEADER, '1960-01-01', '1960-01-10', [], 4),
        minutes_titles: [{ office_printed: 'Leader', sitting_count: 1 }],
      },
      {
        ...buildPrintedRange(
          'Leader of the House',
          '1960-02-01',
          '1960-02-10',
          [],
          6
        ),
        minutes_titles: [{ office_printed: 'Leader', sitting_count: 2 }],
      },
    ].map((range) => ({
      range,
      parliamentNumber: 0,
      legislativeAssemblyElectionYear: null,
    }))

    expect(getOfficeChartMergedText(chartRanges).printings).toEqual([
      {
        title: LEADER,
        lines: [
          '1 January 1960 to 10 January 1960, 4 sittings',
          "Title differs in minutes: Parliament's debate record and its sitting minutes disagree on this office title. This site shows the debate record's title without correcting either record.",
          'The minutes list "Leader" for 1 of these 4 sittings.',
        ],
      },
      {
        title: 'Leader of the House',
        lines: [
          '1 February 1960 to 10 February 1960, 6 sittings',
          'The minutes list "Leader" for 2 of these 6 sittings.',
        ],
      },
    ])
  })
})

describe('getOfficeChartSeatText', () => {
  function getFirstSeatText(
    memberships: PersonMembershipData[],
    legislativeAssemblies: LegislativeAssemblyData[] = [],
    membershipToSeatNote = new Map<PersonMembershipData, SeatNote>()
  ) {
    const [lane] = buildOfficeChartPartyLanes(
      memberships,
      memberships.map((membership) => ({
        parliamentNumber: membership.parliament_number,
        legislativeAssemblyElectionYear:
          membership.legislative_assembly_election_year,
        firstDay: 0,
        lastDay: 0,
      })),
      new Map(),
      membershipToSeatNote
    )
    const [row] = lane.seatRows
    return getOfficeChartSeatText(
      lane,
      row,
      row.spans[0],
      legislativeAssemblies
    )
  }

  it('gives the party, seat, first and last sitting, Parliaments and attendance', () => {
    const tenth = {
      ...buildPersonMembership(10, 'SDA', ['Potong Pasir']),
      first_sitting_date: '2002-03-25',
      last_sitting_date: '2006-04-03',
      present_count: 127,
      absent_count: 8,
    }
    const eleventh = {
      ...buildPersonMembership(11, 'SDA', ['Potong Pasir']),
      first_sitting_date: '2006-11-02',
      last_sitting_date: '2011-04-11',
      present_count: 112,
      absent_count: 15,
    }

    expect(getFirstSeatText([tenth, eleventh])).toEqual({
      barLabels: ['SDA, Potong Pasir'],
      title: 'SDA',
      seat: 'Potong Pasir',
      periods: ['25 March 2002 to 11 April 2011'],
      parliaments: 'Parliaments 10 to 11',
      sittings: 'Present at 239 of 262 sittings',
    })
  })

  it('joins the seats of a group constituency and gives one date for one sitting', () => {
    const membership = {
      ...buildPersonMembership(9, 'PAP', ['Aljunied', 'Kaki Bukit']),
      first_sitting_date: '1997-06-05',
      last_sitting_date: '1997-06-05',
      present_count: 1,
      absent_count: 0,
    }

    expect(getFirstSeatText([membership])).toEqual({
      barLabels: ['PAP, Aljunied, Kaki Bukit'],
      title: 'PAP',
      seat: 'Aljunied, Kaki Bukit',
      periods: ['5 June 1997'],
      parliaments: 'Parliament 9',
      sittings: 'Present at 1 of 1 sitting',
    })
  })

  it('leaves out the seat a Nominated Member prints as the party', () => {
    const membership = buildPersonMembership(
      12,
      'Nominated Member of Parliament',
      ['Nominated Member']
    )

    const seatText = getFirstSeatText([membership])

    expect(seatText.seat).toBe('')
    expect(seatText.barLabels).toEqual(['Nominated Member of Parliament'])
  })

  it('names the term of an Assembly member and gives the attendance line', () => {
    const membership = {
      ...buildPersonMembership(0, 'PAP', ['Tanjong Pagar'], true, 1959),
      first_sitting_date: '1959-07-01',
      last_sitting_date: '1963-08-01',
      present_count: 90,
      absent_count: 10,
    }

    expect(getFirstSeatText([membership], LEGISLATIVE_ASSEMBLIES)).toEqual({
      barLabels: ['PAP, Tanjong Pagar'],
      title: 'PAP',
      seat: 'Tanjong Pagar',
      periods: ['1 July 1959 to 1 August 1963'],
      parliaments: 'Legislative Assembly (1959 to 1963)',
      sittings: 'Present at 90 of 100 sittings',
    })
  })

  it('gives the address count of a head of state in place of attendance', () => {
    const membership = {
      ...buildPersonMembership(0, 'Yang di-Pertuan Negara', [], false, 1959),
      address_count: 2,
    }

    const seatText = getFirstSeatText([membership], LEGISLATIVE_ASSEMBLIES)

    expect(seatText.seat).toBe('')
    expect(seatText.sittings).toBe('Addresses: 2')
    expect(seatText.parliaments).toBe('Legislative Assembly (1959 to 1963)')
  })

  it('lists the term and Parliament 1 of a seat held across them', () => {
    const term1963 = buildPersonMembership(
      0,
      'PAP',
      ['Tanjong Pagar'],
      true,
      1963
    )
    const parliament1 = buildPersonMembership(1, 'PAP', ['Tanjong Pagar'])

    expect(
      getFirstSeatText([term1963, parliament1], LEGISLATIVE_ASSEMBLIES)
        .parliaments
    ).toBe('Legislative Assembly (1963 to 1965), Parliament 1')
  })

  it('leaves out the period and attendance of a seat with no attendance list', () => {
    const membership = buildPersonMembership(6, 'SPP', ['Potong Pasir'], false)

    expect(getFirstSeatText([membership])).toEqual({
      barLabels: ['SPP (not a member), Potong Pasir'],
      title: 'SPP (not a member)',
      seat: 'Potong Pasir',
      periods: [],
      parliaments: 'Parliament 6',
      sittings: '',
    })
  })

  it('ends the period on the day the seat fell vacant', () => {
    const membership = {
      ...buildPersonMembership(15, 'PAP', ['Nee Soon']),
      first_sitting_date: '2025-09-05',
      last_sitting_date: '2026-07-07',
    }

    const seatText = getFirstSeatText(
      [membership],
      [],
      new Map([
        [membership, buildSeatNote([SeatEventKind.VACATED, '2026-07-20'])],
      ])
    )

    expect(seatText.periods).toEqual(['5 September 2025 to 20 July 2026'])
    expect(seatText.barLabels).toEqual(['PAP, Nee Soon'])
  })

  it('gives both stretches of a seat resigned and won back, and names each bar by its own', () => {
    const membership = {
      ...buildPersonMembership(8, 'PAP', ['Marine Parade']),
      first_sitting_date: '1992-01-06',
      last_sitting_date: '1996-12-11',
      present_count: 114,
      absent_count: 3,
    }

    expect(
      getFirstSeatText(
        [membership],
        [],
        new Map([
          [
            membership,
            buildSeatNote(
              [SeatEventKind.VACATED, '1992-12-01'],
              [SeatEventKind.ENTERED, '1992-12-19']
            ),
          ],
        ])
      )
    ).toEqual({
      barLabels: [
        'PAP, Marine Parade, 6 January 1992 to 1 December 1992',
        'PAP, Marine Parade, 19 December 1992 to 11 December 1996',
      ],
      title: 'PAP',
      seat: 'Marine Parade',
      periods: [
        '6 January 1992 to 1 December 1992',
        '19 December 1992 to 11 December 1996',
      ],
      parliaments: 'Parliament 8',
      sittings: 'Present at 114 of 117 sittings',
    })
  })

  it('keeps the bound or the month of a vacancy with no day', () => {
    const membership = {
      ...buildPersonMembership(8, 'PAP', ['Toa Payoh']),
      first_sitting_date: '1992-01-06',
      last_sitting_date: '1993-07-30',
    }
    function getPeriods(precision: Partial<SeatEvent>) {
      const note = buildSeatNote([SeatEventKind.VACATED, '1993-08-31'])
      note.events = [{ ...note.events[0], ...precision }]
      return getFirstSeatText([membership], [], new Map([[membership, note]]))
        .periods
    }

    expect(getPeriods({ datePrecision: DatePrecision.MONTH })).toEqual([
      '6 January 1992 to August 1993',
    ])
    expect(getPeriods({ isDateUpperBound: true })).toEqual([
      '6 January 1992 to 31 August 1993 at the latest',
    ])
  })
})

describe('getOfficeChartRangeText', () => {
  it('gives the printed title, period, Parliament and sittings', () => {
    expect(
      getOfficeChartRangeText({
        range: buildPrintedRange(
          'Prime Minister',
          '1959-07-01',
          '1964-11-19',
          [],
          171
        ),
        parliamentNumber: 0,
        legislativeAssemblyElectionYear: null,
      })
    ).toEqual({
      title: 'Prime Minister',
      period: '1 July 1959 to 19 November 1964',
      parliament: 'Legislative Assembly',
      sittings: '171 sittings',
      note: '',
    })
  })

  it('gives one date and the singular for a range of one sitting', () => {
    expect(
      getOfficeChartRangeText({
        range: SPEAKER_RANGE,
        parliamentNumber: 5,
        legislativeAssemblyElectionYear: null,
      })
    ).toEqual({
      title: 'Mr SPEAKER',
      period: '1 June 1983',
      parliament: 'Parliament 5',
      sittings: '10 sittings',
      note: '',
    })
    expect(
      getOfficeChartRangeText({
        range: buildPrintedRange(
          'Mr SPEAKER',
          '1983-06-01',
          '1983-06-01',
          [],
          1
        ),
        parliamentNumber: 5,
        legislativeAssemblyElectionYear: null,
      }).sittings
    ).toBe('1 sitting')
  })
})

describe('formatOfficeChartMisreadNote', () => {
  it('names the sittings before and after when both neighbours print the title', () => {
    expect(
      formatOfficeChartMisreadNote({
        neighbour_office_printed: 'Prime Minister',
        neighbour_side: OfficeMisreadNeighbourSide.BOTH,
      })
    ).toBe(
      'Likely misprint: Parliament\'s website lists "Prime Minister" at the sittings before and after.'
    )
  })

  it('names only the sittings before at the end of a membership', () => {
    expect(
      formatOfficeChartMisreadNote({
        neighbour_office_printed: 'Minister for National Development',
        neighbour_side: OfficeMisreadNeighbourSide.BEFORE,
      })
    ).toBe(
      'Likely misprint: Parliament\'s website lists "Minister for National Development" at the sittings before.'
    )
  })

  it('names only the sittings after at the start of a membership', () => {
    expect(
      formatOfficeChartMisreadNote({
        neighbour_office_printed: 'Minister for Defence',
        neighbour_side: OfficeMisreadNeighbourSide.AFTER,
      })
    ).toBe(
      'Likely misprint: Parliament\'s website lists "Minister for Defence" at the sittings after.'
    )
  })

  it('puts the note in the text of a misread range', () => {
    expect(
      getOfficeChartRangeText({
        range: {
          ...buildPrintedRange(
            'Prime Ministdr',
            '1985-03-27',
            '1985-03-27',
            [],
            1
          ),
          misread: {
            neighbour_office_printed: 'Prime Minister',
            neighbour_side: OfficeMisreadNeighbourSide.BOTH,
          },
        },
        parliamentNumber: 6,
        legislativeAssemblyElectionYear: null,
      }).note
    ).toBe(
      'Likely misprint: Parliament\'s website lists "Prime Minister" at the sittings before and after.'
    )
  })
})

describe('formatOfficeChartNote', () => {
  const PRINTED = 'Deputy Prime Minister, and Minister for Trade and Industry'
  const MINUTES = 'Deputy Prime Minister and Minister for Trade and Industry'
  const MISREAD = {
    neighbour_office_printed: 'Prime Minister',
    neighbour_side: OfficeMisreadNeighbourSide.BOTH,
  }
  const MISREAD_NOTE = `Likely misprint: Parliament's website lists "Prime Minister" at the sittings before and after.`

  it('gives no note to a range with neither a misread nor a minutes title', () => {
    expect(
      formatOfficeChartNote(
        buildPrintedRange(PRINTED, '2016-01-12', '2016-12-31', [])
      )
    ).toBe('')
  })

  it('gives the misread note alone, unchanged', () => {
    expect(
      formatOfficeChartNote({
        ...buildPrintedRange(PRINTED, '2016-01-12', '2016-12-31', []),
        misread: MISREAD,
      })
    ).toBe(MISREAD_NOTE)
  })

  it('opens a minutes-only note with its lead and counts n of m', () => {
    expect(
      formatOfficeChartNote({
        ...buildPrintedRange(PRINTED, '2016-01-12', '2016-12-31', [], 12),
        minutes_titles: [{ office_printed: MINUTES, sitting_count: 3 }],
      })
    ).toBe(
      `Title differs in minutes: Parliament's debate record and its sitting minutes disagree on this office title. This site shows the debate record's title without correcting either record. The minutes list "${MINUTES}" for 3 of these 12 sittings.`
    )
  })

  it('uses the one-sitting wording when the range has one sitting', () => {
    expect(
      formatOfficeChartNote({
        ...buildPrintedRange(PRINTED, '2016-01-12', '2016-01-12', [], 1),
        minutes_titles: [{ office_printed: MINUTES, sitting_count: 1 }],
      })
    ).toBe(
      `Title differs in minutes: Parliament's debate record and its sitting minutes disagree on this office title. This site shows the debate record's title without correcting either record. The minutes list "${MINUTES}" for this sitting.`
    )
  })

  it('starts the minutes note on a new line after a misread note', () => {
    expect(
      formatOfficeChartNote({
        ...buildPrintedRange(PRINTED, '2016-01-12', '2016-12-31', [], 12),
        misread: MISREAD,
        minutes_titles: [{ office_printed: MINUTES, sitting_count: 2 }],
      })
    ).toBe(
      `${MISREAD_NOTE}\nTitle differs in minutes: Parliament's debate record and its sitting minutes disagree on this office title. This site shows the debate record's title without correcting either record. The minutes list "${MINUTES}" for 2 of these 12 sittings.`
    )
  })

  it('adds one sentence for each minutes title', () => {
    expect(
      formatOfficeChartNote({
        ...buildPrintedRange(PRINTED, '2016-01-12', '2016-12-31', [], 12),
        minutes_titles: [
          { office_printed: MINUTES, sitting_count: 2 },
          { office_printed: 'Minister for Trade', sitting_count: 1 },
        ],
      })
    ).toBe(
      `Title differs in minutes: Parliament's debate record and its sitting minutes disagree on this office title. This site shows the debate record's title without correcting either record. The minutes list "${MINUTES}" for 2 of these 12 sittings. The minutes list "Minister for Trade" for 1 of these 12 sittings.`
    )
  })
})

describe('formatOfficeChartParliament', () => {
  it('labels the Legislative Assembly column Assembly', () => {
    expect(formatOfficeChartParliament(0, null)).toBe('Assembly')
    expect(formatOfficeChartParliament(5, null)).toBe('5')
  })

  it('labels each Assembly term column by its election year', () => {
    expect(formatOfficeChartParliament(0, 1955)).toBe('1955')
    expect(formatOfficeChartParliament(0, 1959)).toBe('1959')
    expect(formatOfficeChartParliament(0, 1963)).toBe('1963')
  })
})

describe('fitOfficeChartLabels', () => {
  it('centres labels that fit their columns', () => {
    expect(fitOfficeChartLabels([20, 20, 20], 300)).toEqual([
      { align: OfficeChartLabelAlign.CENTRE, isVisible: true },
      { align: OfficeChartLabelAlign.CENTRE, isVisible: true },
      { align: OfficeChartLabelAlign.CENTRE, isVisible: true },
    ])
  })

  it('stops a label wider than its column at the chart edge', () => {
    expect(fitOfficeChartLabels([60, 60], 100)).toEqual([
      { align: OfficeChartLabelAlign.START, isVisible: true },
      { align: OfficeChartLabelAlign.END, isVisible: false },
    ])
  })

  it('hides a label that starts less than 6 px after the last one shown', () => {
    expect(fitOfficeChartLabels([28, 28, 28], 90)).toEqual([
      { align: OfficeChartLabelAlign.CENTRE, isVisible: true },
      { align: OfficeChartLabelAlign.CENTRE, isVisible: false },
      { align: OfficeChartLabelAlign.CENTRE, isVisible: true },
    ])
  })
})
