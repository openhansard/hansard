import type { OfficeLaneData, PrintedRangeData } from '@/api/offices/getOffices'
import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import {
  AttendanceOfficeSource,
  OfficeClass,
  OfficeMisreadNeighbourSide,
} from '@/constants/offices/enums'
import {
  buildOfficeChartColumns,
  buildOfficeChartLanes,
  fitOfficeChartLabels,
  formatOfficeChartMisreadNote,
  formatOfficeChartParliament,
  getOfficeChartBarSpan,
  getOfficeChartPercent,
  getOfficeChartRangeText,
  getOfficeChartYearLabel,
  OfficeChartLabelAlign,
} from '@/lib/officeChart'
import { describe, expect, it } from 'vitest'

const LAW = 'Law'
const HOME_AFFAIRS = 'Home Affairs'
const WIDE_COLUMN_PIXELS = 100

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

function measureNoWidth(): number {
  return 0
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
  it('runs from the first to the last Parliament with an office or a Bill', () => {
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

describe('getOfficeChartYearLabel', () => {
  it('shortens the last year within a century and keeps it across one', () => {
    expect(
      getOfficeChartYearLabel(
        {
          parliamentNumber: 5,
          firstDay: Date.UTC(1981, 1, 3),
          lastDay: Date.UTC(1984, 10, 20),
        },
        WIDE_COLUMN_PIXELS,
        measureNoWidth
      )
    ).toBe('1981–84')
    expect(
      getOfficeChartYearLabel(
        {
          parliamentNumber: 9,
          firstDay: Date.UTC(1997, 4, 26),
          lastDay: Date.UTC(2001, 7, 16),
        },
        WIDE_COLUMN_PIXELS,
        measureNoWidth
      )
    ).toBe('1997–2001')
  })

  it('gives one year for a Parliament that sat within one', () => {
    expect(
      getOfficeChartYearLabel(
        {
          parliamentNumber: 15,
          firstDay: Date.UTC(2025, 8, 5),
          lastDay: Date.UTC(2025, 10, 4),
        },
        WIDE_COLUMN_PIXELS,
        measureNoWidth
      )
    ).toBe('2025')
  })

  const column = {
    parliamentNumber: 5,
    firstDay: Date.UTC(1981, 1, 3),
    lastDay: Date.UTC(1984, 10, 20),
  }

  it('keeps the span when it fits the column less 4 px', () => {
    expect(getOfficeChartYearLabel(column, 54, () => 50)).toBe('1981–84')
  })

  it('falls back to the first year when the span is wider', () => {
    expect(getOfficeChartYearLabel(column, 53, () => 50)).toBe('1981')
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
