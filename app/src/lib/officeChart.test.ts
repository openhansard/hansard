import type { OfficeLaneData, PrintedRangeData } from '@/api/offices/getOffices'
import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type { PersonMembershipData } from '@/api/people/getPerson'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import {
  AttendanceOfficeSource,
  OfficeClass,
  OfficeMisreadNeighbourSide,
} from '@/constants/offices/enums'
import { DatePrecision } from '@/constants/people/enums'
import type { OfficeChartColumn } from '@/lib/officeChart'
import {
  buildOfficeChartColumns,
  buildOfficeChartLanes,
  buildOfficeChartPartyLanes,
  fitOfficeChartLabels,
  formatOfficeChartAssemblyGapNote,
  formatOfficeChartMisreadNote,
  formatOfficeChartNote,
  formatOfficeChartParliament,
  getOfficeChartBarSpan,
  getOfficeChartPercent,
  getOfficeChartRangeText,
  getOfficeChartSeatText,
  OfficeChartLabelAlign,
  separateOfficeChartBarSpans,
} from '@/lib/officeChart'
import type { PartyAffiliationData, PartyNote } from '@/types/people/interfaces'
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
  ranges: PrintedRangeData[]
): PersonPrintedRangesMembershipData {
  return {
    membership_id: parliamentNumber + 1000,
    parliament_number: parliamentNumber,
    is_continued_into_parliament_1: false,
    ranges,
  }
}

function buildPersonMembership(
  parliamentNumber: number,
  party: string,
  constituencies: string[],
  isMember = true
): PersonMembershipData {
  return {
    parliament_number: parliamentNumber,
    party,
    party_affiliations: [],
    is_legislative_assembly: false,
    is_member: isMember,
    constituencies,
    first_sitting_date: null,
    last_sitting_date: null,
    present_count: 0,
    absent_count: 0,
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
      [8],
      PARLIAMENTS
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
      PARLIAMENTS
    )

    expect(columns).toEqual([
      {
        parliamentNumber: 5,
        firstDay: Date.UTC(1981, 0, 20),
        lastDay: Date.UTC(1985, 0, 10),
      },
    ])
  })
})

describe('buildOfficeChartPartyLanes', () => {
  const columns = [6, 7, 8, 9].map((parliamentNumber) => ({
    parliamentNumber,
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
            spans: [{ firstIndex: 0, lastIndex: 0, memberships: [teckGhee] }],
          },
          {
            constituencies: ['Ang Mo Kio'],
            isPrinted: true,
            spans: [
              {
                firstIndex: 1,
                lastIndex: 2,
                memberships: [angMoKioSeventh, angMoKioEighth],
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

describe('formatOfficeChartAssemblyGapNote', () => {
  const ASSEMBLY_GAP_NOTE =
    'The archive holds no party or seat for the Legislative Assembly years.'
  const parliaments = [
    buildParliament(0, '1955-04-22', '1965-06-16'),
    buildParliament(1, '1965-12-08', '1968-01-24'),
    buildParliament(2, '1968-05-06', '1972-06-02'),
    buildParliament(3, '1972-10-12', '1976-11-24'),
  ]
  const assemblyColumns = buildOfficeChartColumns([], [0, 3], parliaments)

  function buildPartyAffiliation(
    party: string,
    startedOn: string
  ): PartyAffiliationData {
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

  function formatNote(
    columns: OfficeChartColumn[],
    memberships: PersonMembershipData[],
    membershipToPartyNote = new Map<PersonMembershipData, PartyNote>()
  ): string {
    return formatOfficeChartAssemblyGapNote(
      columns,
      buildOfficeChartPartyLanes(memberships, columns, membershipToPartyNote)
    )
  }

  it('notes the blank Assembly cell of a person first stored in Parliament 1', () => {
    expect(
      formatNote(assemblyColumns, [
        buildPersonMembership(1, 'PAP', ['Tanjong Pagar']),
      ])
    ).toBe(ASSEMBLY_GAP_NOTE)
  })

  it('points to the party note that lists the Assembly years', () => {
    const membership = buildPersonMembership(1, 'BS', ['Thomson'])
    const note = {
      number: 1,
      label: 'Parliament 1',
      partyAffiliations: [
        buildPartyAffiliation('PAP', '1959-05-30'),
        buildPartyAffiliation('BS', '1961-11-22'),
      ],
    }

    expect(
      formatNote(assemblyColumns, [membership], new Map([[membership, note]]))
    ).toBe(
      `${ASSEMBLY_GAP_NOTE} Note 1 below lists the parties of those years.`
    )
  })

  it('does not point to a party note that starts after the Assembly years', () => {
    const firstMembership = buildPersonMembership(1, 'PAP', ['Thomson'])
    const thirdMembership = buildPersonMembership(3, 'IND', ['Thomson'])
    const note = {
      number: 1,
      label: 'Parliament 3',
      partyAffiliations: [buildPartyAffiliation('IND', '1973-03-01')],
    }

    expect(
      formatNote(
        assemblyColumns,
        [firstMembership, thirdMembership],
        new Map([[thirdMembership, note]])
      )
    ).toBe(ASSEMBLY_GAP_NOTE)
  })

  it('is empty when a party bar covers the Assembly column', () => {
    expect(
      formatNote(assemblyColumns, [
        buildPersonMembership(0, 'PAP', ['Tanjong Pagar']),
        buildPersonMembership(1, 'PAP', ['Tanjong Pagar']),
      ])
    ).toBe('')
  })

  it('is empty when the chart starts after the Assembly', () => {
    expect(
      formatNote(buildOfficeChartColumns([], [1, 3], parliaments), [
        buildPersonMembership(1, 'PAP', ['Tanjong Pagar']),
      ])
    ).toBe('')
  })

  it('is empty for a person with no party lane', () => {
    expect(formatNote(assemblyColumns, [])).toBe('')
  })
})

describe('getOfficeChartPercent', () => {
  const columns = buildOfficeChartColumns(
    [buildMembership(5, [MINISTER_OF_STATE_RANGE])],
    [6],
    PARLIAMENTS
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

describe('separateOfficeChartBarSpans', () => {
  it('moves a bar 2 px clear of a one-sitting bar drawn over it', () => {
    const [first, second] = separateOfficeChartBarSpans(
      [
        { left: 1.875, width: 0 },
        { left: 9.625, width: 0 },
      ],
      80
    )

    expect(first.left).toBe(1.875)
    expect(second.left).toBeCloseTo(14.375)
  })

  it('keeps a range that carries on into the next Parliament touching the one before', () => {
    const spans = [
      { left: 0, width: 50 },
      { left: 50, width: 50 },
    ]
    expect(separateOfficeChartBarSpans(spans, 400)).toEqual(spans)
  })

  it('leaves bars that are already apart where they are', () => {
    const spans = [
      { left: 0, width: 10 },
      { left: 50, width: 10 },
    ]
    expect(separateOfficeChartBarSpans(spans, 400)).toEqual(spans)
  })

  it('keeps a row on its true dates when spacing it out would pass the end', () => {
    const ranges = [
      ['The Honourable Mr SPEAKER', '1955-04-22', '1957-08-21'],
      ['The Honourable Mr Speaker', '1957-09-11', '1957-09-11'],
      ['The Honourable Mr SPEAKER', '1957-09-12', '1959-03-19'],
      ['Mr SPEAKER', '1959-07-01', '1960-08-05'],
      ['Mr Speaker', '1960-08-08', '1960-08-11'],
      ['Mr SPEAKER', '1960-09-21', '1960-11-29'],
      ['Mr Speaker', '1960-12-08', '1960-12-08'],
      ['Mr SPEAKER', '1960-12-09', '1960-12-15'],
      ['Mr Speaker', '1960-12-19', '1960-12-23'],
      ['Mr SPEAKER', '1960-12-29', '1963-08-01'],
    ].map(([officePrinted, firstSittingDate, lastSittingDate]) =>
      buildPrintedRange(officePrinted, firstSittingDate, lastSittingDate, [])
    )
    const columns = buildOfficeChartColumns(
      [buildMembership(0, ranges)],
      [0],
      PARLIAMENTS
    )
    const spans = ranges.map((range) => getOfficeChartBarSpan(columns, range))

    expect(separateOfficeChartBarSpans(spans, 80)).toEqual(spans)
  })

  it('keeps a row on its true dates when spacing it out would cover a later range', () => {
    const spans = [
      { left: 0, width: 0 },
      { left: 1, width: 0 },
      { left: 2, width: 48 },
      { left: 50, width: 50 },
    ]
    expect(separateOfficeChartBarSpans(spans, 400)).toEqual(spans)
  })

  it('draws every bar of a crowded row in date order', () => {
    const assemblyRanges = [
      ['Deputy Prime Minister', '1959-07-01', '1959-07-01'],
      [
        'Deputy Prime Minister and Leader of the House',
        '1959-07-15',
        '1960-06-01',
      ],
      [
        'Deputy Prime Minister, Minister for National Development and Leader of the House',
        '1960-07-20',
        '1960-08-04',
      ],
      [
        'Deputy Prime Minister, Minister for National Development, and Leader of the House',
        '1960-08-05',
        '1960-08-05',
      ],
      [
        'Deputy Prime Minister, Minister for National Development and Leader of the House',
        '1960-08-08',
        '1960-08-11',
      ],
      [
        'Deputy Prime Minister and Leader of the House',
        '1960-09-21',
        '1963-07-24',
      ],
      [
        'Deputy Prime Minster and Leader of the House',
        '1963-07-25',
        '1963-07-25',
      ],
      [
        'Deputy Prime Minister and Leader of the House',
        '1963-07-26',
        '1963-07-26',
      ],
      [
        'Deputy Prime Minster and Leader of the House',
        '1963-07-29',
        '1963-07-30',
      ],
      [
        'Deputy Prime Minister and Leader of the House',
        '1963-07-31',
        '1965-06-16',
      ],
    ].map(([officePrinted, firstSittingDate, lastSittingDate]) =>
      buildPrintedRange(officePrinted, firstSittingDate, lastSittingDate, [])
    )
    const firstParliamentRanges = [
      [
        'Deputy Prime Minister and Leader of the House',
        '1965-12-08',
        '1965-12-22',
      ],
      [
        'Deputy. Prime Minister and Leader of the House',
        '1965-12-23',
        '1965-12-23',
      ],
      [
        'Deputy Prime Minister and Leader of the House',
        '1965-12-24',
        '1968-01-24',
      ],
    ].map(([officePrinted, firstSittingDate, lastSittingDate]) =>
      buildPrintedRange(officePrinted, firstSittingDate, lastSittingDate, [])
    )
    const columns = buildOfficeChartColumns(
      [
        buildMembership(0, assemblyRanges),
        buildMembership(1, firstParliamentRanges),
      ],
      [0, 1, 2],
      [
        buildParliament(0, '1955-04-22', '1965-06-16'),
        buildParliament(1, '1965-12-08', '1968-01-24'),
        buildParliament(2, '1968-05-06', '1972-06-02'),
      ]
    )
    const spans = [...assemblyRanges, ...firstParliamentRanges].map((range) =>
      getOfficeChartBarSpan(columns, range)
    )

    for (const trackWidth of [120, 240, 740]) {
      const lefts = separateOfficeChartBarSpans(spans, trackWidth).map(
        (span) => span.left
      )
      expect(lefts).toEqual([...lefts].sort((a, b) => a - b))
    }
  })

  it('still spaces out a row whose one-sitting bar on the last sitting passes the end', () => {
    const [first, second, last] = separateOfficeChartBarSpans(
      [
        { left: 0, width: 0 },
        { left: 5, width: 0 },
        { left: 100, width: 0 },
      ],
      80
    )

    expect(first.left).toBe(0)
    expect(second.left).toBeCloseTo(12.5)
    expect(last.left).toBe(100)
  })
})

describe('getOfficeChartSeatText', () => {
  function getFirstSeatText(
    memberships: PersonMembershipData[],
    parliamentNumbers: number[]
  ) {
    const [lane] = buildOfficeChartPartyLanes(
      memberships,
      parliamentNumbers.map((parliamentNumber) => ({
        parliamentNumber,
        firstDay: 0,
        lastDay: 0,
      })),
      new Map()
    )
    const [row] = lane.seatRows
    return getOfficeChartSeatText(lane, row, row.spans[0])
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

    expect(getFirstSeatText([tenth, eleventh], [10, 11])).toEqual({
      label: 'SDA, Potong Pasir',
      title: 'SDA',
      seat: 'Potong Pasir',
      period: '25 March 2002 to 11 April 2011',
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

    expect(getFirstSeatText([membership], [9])).toEqual({
      label: 'PAP, Aljunied, Kaki Bukit',
      title: 'PAP',
      seat: 'Aljunied, Kaki Bukit',
      period: '5 June 1997',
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

    const seatText = getFirstSeatText([membership], [12])

    expect(seatText.seat).toBe('')
    expect(seatText.label).toBe('Nominated Member of Parliament')
  })

  it('leaves out the period and attendance of a seat with no attendance list', () => {
    const membership = buildPersonMembership(6, 'SPP', ['Potong Pasir'], false)

    expect(getFirstSeatText([membership], [6])).toEqual({
      label: 'SPP (not a member), Potong Pasir',
      title: 'SPP (not a member)',
      seat: 'Potong Pasir',
      period: '',
      parliaments: 'Parliament 6',
      sittings: '',
    })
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
      getOfficeChartRangeText({ range: SPEAKER_RANGE, parliamentNumber: 5 })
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
      }).sittings
    ).toBe('1 sitting')
  })
})

describe('formatOfficeChartMisreadNote', () => {
  it('names the sittings before and after when both neighbours print the title', () => {
    expect(
      formatOfficeChartMisreadNote('Prime Ministdr', {
        neighbour_office_printed: 'Prime Minister',
        neighbour_side: OfficeMisreadNeighbourSide.BOTH,
      })
    ).toBe(
      "Parliament's copy reads 'Prime Ministdr' here. The sittings before and after read 'Prime Minister'."
    )
  })

  it('names only the sittings before at the end of a membership', () => {
    expect(
      formatOfficeChartMisreadNote('Minister for Nrational Development', {
        neighbour_office_printed: 'Minister for National Development',
        neighbour_side: OfficeMisreadNeighbourSide.BEFORE,
      })
    ).toBe(
      "Parliament's copy reads 'Minister for Nrational Development' here. The sittings before read 'Minister for National Development'."
    )
  })

  it('names only the sittings after at the start of a membership', () => {
    expect(
      formatOfficeChartMisreadNote('Minister for Dgence', {
        neighbour_office_printed: 'Minister for Defence',
        neighbour_side: OfficeMisreadNeighbourSide.AFTER,
      })
    ).toBe(
      "Parliament's copy reads 'Minister for Dgence' here. The sittings after read 'Minister for Defence'."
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
      }).note
    ).toBe(
      "Parliament's copy reads 'Prime Ministdr' here. The sittings before and after read 'Prime Minister'."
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
  const MISREAD_NOTE = `Parliament's copy reads '${PRINTED}' here. The sittings before and after read 'Prime Minister'.`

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

  it('opens a minutes-only note with the range title and counts n of m', () => {
    expect(
      formatOfficeChartNote({
        ...buildPrintedRange(PRINTED, '2016-01-12', '2016-12-31', [], 12),
        minutes_titles: [{ office_printed: MINUTES, sitting_count: 3 }],
      })
    ).toBe(
      `Parliament's copy reads '${PRINTED}' here. Parliament's minutes for 3 of these 12 sittings, the Votes and Proceedings, read '${MINUTES}'.`
    )
  })

  it('uses the one-sitting wording when the range has one sitting', () => {
    expect(
      formatOfficeChartNote({
        ...buildPrintedRange(PRINTED, '2016-01-12', '2016-01-12', [], 1),
        minutes_titles: [{ office_printed: MINUTES, sitting_count: 1 }],
      })
    ).toBe(
      `Parliament's copy reads '${PRINTED}' here. Parliament's minutes for this sitting, the Votes and Proceedings, read '${MINUTES}'.`
    )
  })

  it('prints the opening once when a misread and minutes titles meet', () => {
    expect(
      formatOfficeChartNote({
        ...buildPrintedRange(PRINTED, '2016-01-12', '2016-12-31', [], 12),
        misread: MISREAD,
        minutes_titles: [{ office_printed: MINUTES, sitting_count: 2 }],
      })
    ).toBe(
      `${MISREAD_NOTE} Parliament's minutes for 2 of these 12 sittings, the Votes and Proceedings, read '${MINUTES}'.`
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
      `Parliament's copy reads '${PRINTED}' here. Parliament's minutes for 2 of these 12 sittings, the Votes and Proceedings, read '${MINUTES}'. Parliament's minutes for 1 of these 12 sittings, the Votes and Proceedings, read 'Minister for Trade'.`
    )
  })
})

describe('formatOfficeChartParliament', () => {
  it('labels the Legislative Assembly column Assembly', () => {
    expect(formatOfficeChartParliament(0)).toBe('Assembly')
    expect(formatOfficeChartParliament(5)).toBe('5')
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
