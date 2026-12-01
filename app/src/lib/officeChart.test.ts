import type { OfficeLaneData, PrintedRangeData } from '@/api/offices/getOffices'
import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type { PersonMembershipData } from '@/api/people/getPerson'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import {
  AttendanceOfficeSource,
  OfficeClass,
  OfficeMisreadNeighbourSide,
} from '@/constants/offices/enums'
import {
  buildOfficeChartColumns,
  buildOfficeChartLanes,
  buildOfficeChartPartyLanes,
  fitOfficeChartLabels,
  formatOfficeChartMisreadNote,
  formatOfficeChartParliament,
  getOfficeChartBarSpan,
  getOfficeChartPercent,
  getOfficeChartRangeText,
  OfficeChartLabelAlign,
} from '@/lib/officeChart'
import { describe, expect, it } from 'vitest'

const LAW = 'Law'
const HOME_AFFAIRS = 'Home Affairs'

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
    { name: LAW, role: 'Minister of State' },
    { name: HOME_AFFAIRS, role: 'Minister of State' },
  ]
)

const SECOND_MINISTER_RANGE = buildPrintedRange(
  'Minister for Home Affairs and Second Minister for Law',
  '1985-02-25',
  '1988-08-12',
  [
    { name: HOME_AFFAIRS, role: 'Minister' },
    { name: LAW, role: 'Second Minister' },
  ]
)

const SPEAKER_RANGE = buildPrintedRange(
  'Mr SPEAKER',
  '1983-06-01',
  '1983-06-01',
  [{ name: 'Speaker', role: '' }]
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
          { name: LAW, role: 'Minister' },
        ]),
        buildPrintedRange('Law', '1981-04-01', '1981-05-01', [
          { name: LAW, role: '' },
        ]),
      ]),
    ])

    expect(lanes[0].rows.map((row) => row.role)).toEqual(['', 'Minister'])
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
    const lanes = buildOfficeChartPartyLanes(
      [
        buildPersonMembership(8, 'PAP', ['Ang Mo Kio']),
        buildPersonMembership(6, 'PAP', ['Teck Ghee']),
        buildPersonMembership(7, 'PAP', ['Ang Mo Kio']),
      ],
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
            spans: [{ firstIndex: 0, lastIndex: 0 }],
          },
          {
            constituencies: ['Ang Mo Kio'],
            isPrinted: true,
            spans: [{ firstIndex: 1, lastIndex: 2 }],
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
    expect(lanes[0].seatRows[0].spans).toEqual([
      { firstIndex: 0, lastIndex: 0 },
      { firstIndex: 3, lastIndex: 3 },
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
    const note = { number: 1, label: 'Parliament 6', partyAffiliations: [] }
    const lanes = buildOfficeChartPartyLanes(
      memberships,
      columns,
      new Map(memberships.map((membership) => [membership, note]))
    )

    expect(lanes[0].seatRows[0].isPrinted).toBe(false)
    expect(lanes[0].notes).toEqual([note])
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
