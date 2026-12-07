import type {
  GetAllMinistriesResponse,
  MinistryIndexEntryData,
  MinistryIndexHolderData,
  MinistryIndexRenameData,
} from '@/api/offices/getAllMinistries'
import type {
  MinistryPageHolderData,
  MinistryPrintedNameData,
  MinistryRenameData,
  MinistrySeeAlsoData,
} from '@/api/offices/getMinistry'
import type { PrintedRangeData } from '@/api/offices/getOffices'
import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import {
  AttendanceOfficeSource,
  MinistrySeeAlsoDirection,
  OfficeClass,
} from '@/constants/offices/enums'
import { LEGISLATIVE_ASSEMBLIES } from '@/lib/__fixtures__/legislativeAssemblies'
import {
  buildMinistryChartLanes,
  buildMinistryChartYearLabels,
  formatEffectiveDatePrinted,
  formatMinistryHolderLines,
  formatMinistryNamePeriod,
  formatMinistryNoteMarkerName,
  formatMinistryNoteRenameLine,
  formatMinistryRenameLine,
  formatMinistrySeeAlsoLine,
  formatMinistrySourceLine,
  formatMinistryVacancy,
  formatMinistryYears,
  getMinistryChartLaneLabel,
  getMinistryFootnotes,
  getMinistryNameParliamentNumbers,
  getMinistrySourceReportSlug,
} from '@/lib/ministries'
import type { OfficeChartColumn } from '@/lib/officeChart'
import { describe, expect, it } from 'vitest'

const MINISTER = 'Minister'
const ACTING_MINISTER = 'Acting Minister'
const ACTING_MINISTER_IN_CHARGE = 'Acting Minister-in-charge'
const PAGE_NAME = 'Law'

function buildIndexHolder(name: string, role: string): MinistryIndexHolderData {
  return { name, role }
}

function buildPrintedRange(
  firstSittingDate: string,
  roles: string[]
): PrintedRangeData {
  return {
    office_printed: 'Minister for Law',
    office_class: OfficeClass.MINISTER,
    ministries: [],
    lanes: roles.map((role) => ({ name: PAGE_NAME, role, slug: 'law' })),
    sitting_count: 3,
    first_print: {
      sitting_date: firstSittingDate,
      entry_line_printed: 'Minister for Law',
      source: AttendanceOfficeSource.AFTER_CONSTITUENCY_BRACKET,
      extracted_at: '2026-11-01T00:00:00',
    },
    last_print: {
      sitting_date: firstSittingDate,
      entry_line_printed: 'Minister for Law',
      source: AttendanceOfficeSource.AFTER_CONSTITUENCY_BRACKET,
      extracted_at: '2026-11-01T00:00:00',
    },
    misread: null,
    minutes_titles: [],
  }
}

function buildPageHolder(
  name: string,
  ranges: PrintedRangeData[]
): MinistryPageHolderData {
  return {
    person_id: 1,
    person_slug: name.toLowerCase(),
    name,
    memberships: [
      {
        membership_id: 1,
        parliament_number: 12,
        legislative_assembly_election_year: null,
        is_continued_into_parliament_1: false,
        ranges,
      },
    ],
  }
}

function buildSeeAlso(
  direction: MinistrySeeAlsoDirection,
  effectiveDatePrinted: string
): MinistrySeeAlsoData {
  return {
    direction,
    slug: 'community-development-youth-and-sports',
    name: 'Community Development, Youth and Sports',
    effective_date_printed: effectiveDatePrinted,
    source_url: 'https://example.sg/history',
  }
}

function buildParliament(
  parliamentNumber: number,
  firstSittingDate: string
): ParliamentData {
  return {
    parliament_number: parliamentNumber,
    sitting_count: 0,
    report_count: 0,
    text_report_count: 0,
    first_sitting_date: firstSittingDate,
    last_sitting_date: firstSittingDate,
  }
}

function buildPrintedName(
  firstSittingDate: string,
  lastSittingDate: string
): MinistryPrintedNameData {
  return {
    name: 'Law',
    first_sitting_date: firstSittingDate,
    last_sitting_date: lastSittingDate,
    renamed_to: null,
  }
}

function buildColumn(parliamentNumber: number): OfficeChartColumn {
  return {
    parliamentNumber,
    legislativeAssemblyElectionYear: null,
    firstDay: 0,
    lastDay: 1,
  }
}

function buildIndexRename(
  earlierName: string,
  laterName: string,
  effectiveDatePrinted: string
): MinistryIndexRenameData {
  return {
    earlier_name: earlierName,
    later_name: laterName,
    effective_date_printed: effectiveDatePrinted,
    source_url: 'https://example.sg/mse',
  }
}

function buildIndexEntry(
  name: string,
  renames: MinistryIndexRenameData[]
): MinistryIndexEntryData {
  return {
    slug: name.toLowerCase(),
    name,
    first_sitting_date: '2020-01-01',
    last_sitting_date: '2026-11-04',
    holders: [],
    vacant_since: null,
    renames,
    is_ministry_with_questions: false,
  }
}

function buildMinistriesResponse(
  groups: Partial<GetAllMinistriesResponse>
): GetAllMinistriesResponse {
  return {
    ministries: [],
    portfolios: [],
    offices: [],
    former_ministries: [],
    former_offices: [],
    ...groups,
  }
}

describe('formatMinistryHolderLines', () => {
  it('prints a role after each name in the Prime Minister’s Office', () => {
    expect(
      formatMinistryHolderLines(
        [
          buildIndexHolder('Lawrence Wong', 'Prime Minister'),
          buildIndexHolder('Gan Kim Yong', 'Deputy Prime Minister'),
        ],
        true
      )
    ).toEqual([
      'Lawrence Wong, Prime Minister',
      'Gan Kim Yong, Deputy Prime Minister',
    ])
  })

  it('prints one Minister as a plain name', () => {
    expect(
      formatMinistryHolderLines(
        [buildIndexHolder('Lawrence Wong', MINISTER)],
        false
      )
    ).toEqual(['Lawrence Wong'])
  })

  it('joins two Ministers with and', () => {
    expect(
      formatMinistryHolderLines(
        [
          buildIndexHolder('Gan Kim Yong', MINISTER),
          buildIndexHolder('Tan See Leng', MINISTER),
        ],
        false
      )
    ).toEqual(['Gan Kim Yong and Tan See Leng'])
  })

  it('joins three Ministers with an Oxford comma', () => {
    expect(
      formatMinistryHolderLines(
        [
          buildIndexHolder('A Tan', MINISTER),
          buildIndexHolder('B Lim', MINISTER),
          buildIndexHolder('C Ng', MINISTER),
        ],
        false
      )
    ).toEqual(['A Tan, B Lim, and C Ng'])
  })

  it('adds the role after an Acting Minister', () => {
    expect(
      formatMinistryHolderLines(
        [
          buildIndexHolder('A Tan', MINISTER),
          buildIndexHolder('B Lim', ACTING_MINISTER),
        ],
        false
      )
    ).toEqual(['A Tan', 'B Lim, Acting Minister'])
  })

  it('adds the role after an Acting Minister-in-charge', () => {
    expect(
      formatMinistryHolderLines(
        [buildIndexHolder('C Ng', ACTING_MINISTER_IN_CHARGE)],
        false
      )
    ).toEqual(['C Ng, Acting Minister-in-charge'])
  })
})

describe('formatMinistryVacancy', () => {
  it('prints the date the office fell vacant', () => {
    expect(formatMinistryVacancy('2026-01-15')).toBe(
      'Vacant since 15 January 2026'
    )
  })
})

describe('formatMinistryYears', () => {
  it('prints two years as a range', () => {
    expect(formatMinistryYears('1968-03-01', '1981-07-02')).toBe('1968 to 1981')
  })

  it('prints one year when both years match', () => {
    expect(formatMinistryYears('1968-03-01', '1968-11-02')).toBe('1968')
  })
})

describe('formatEffectiveDatePrinted', () => {
  it('prints a year alone', () => {
    expect(formatEffectiveDatePrinted('1959')).toBe('1959')
  })

  it('prints a month and year', () => {
    expect(formatEffectiveDatePrinted('2004-09')).toBe('September 2004')
  })

  it('prints a full date', () => {
    expect(formatEffectiveDatePrinted('2012-11-01')).toBe('1 November 2012')
  })
})

describe('formatMinistryRenameLine', () => {
  it('fills the new name and the date', () => {
    const rename: MinistryRenameData = {
      name: 'Labour',
      effective_date_printed: '1959',
      source_title: 'MOM, 70th Anniversary Book',
      source_url: 'https://example.sg/mom',
    }
    expect(formatMinistryRenameLine(rename)).toBe(
      'Renamed Ministry of Labour, 1959'
    )
  })
})

describe('formatMinistrySeeAlsoLine', () => {
  it('words the line for work taken over by another ministry', () => {
    expect(
      formatMinistrySeeAlsoLine(
        buildSeeAlso(MinistrySeeAlsoDirection.TO_OTHER, '2012-11-01')
      )
    ).toBe(
      'Work taken over by the new Ministry of Community Development, Youth and Sports, 1 November 2012'
    )
  })

  it('words the line for work this ministry took over', () => {
    expect(
      formatMinistrySeeAlsoLine(
        buildSeeAlso(MinistrySeeAlsoDirection.FROM_OTHER, '1985')
      )
    ).toBe(
      'Took over work from the Ministry of Community Development, Youth and Sports, 1985'
    )
  })
})

describe('formatMinistrySourceLine', () => {
  it('fills the source title', () => {
    expect(formatMinistrySourceLine('Ministry history')).toBe(
      'Source: Ministry history'
    )
  })
})

describe('getMinistryChartLaneLabel', () => {
  it('names the page for a blank role', () => {
    expect(getMinistryChartLaneLabel('', 'Speaker')).toBe('Speaker')
  })

  it('keeps a printed role', () => {
    expect(getMinistryChartLaneLabel(MINISTER, 'Law')).toBe(MINISTER)
  })
})

describe('formatMinistryNamePeriod', () => {
  it('prints two dates as a range', () => {
    expect(
      formatMinistryNamePeriod(buildPrintedName('1968-03-01', '1981-07-02'))
    ).toBe('1 March 1968 to 2 July 1981')
  })

  it('prints one date when both match', () => {
    expect(
      formatMinistryNamePeriod(buildPrintedName('1968-03-01', '1968-03-01'))
    ).toBe('1 March 1968')
  })
})

describe('getMinistryNameParliamentNumbers', () => {
  it('lists the Parliaments the name was printed in, lowest first', () => {
    const parliaments = [
      { ...buildParliament(13, '2016-01-15'), last_sitting_date: '2020-06-01' },
      { ...buildParliament(12, '2011-10-10'), last_sitting_date: '2015-08-01' },
      { ...buildParliament(14, '2020-08-31'), last_sitting_date: '2025-04-01' },
    ]
    expect(
      getMinistryNameParliamentNumbers(
        buildPrintedName('2014-02-03', '2017-05-06'),
        parliaments
      )
    ).toEqual([12, 13])
  })
})

describe('buildMinistryChartYearLabels', () => {
  it('gives the year each column’s Parliament first sat', () => {
    const parliaments = [
      buildParliament(0, '1955-04-22'),
      buildParliament(12, '2011-10-10'),
      buildParliament(13, '2016-01-15'),
    ]
    expect(
      buildMinistryChartYearLabels(
        [buildColumn(0), buildColumn(12), buildColumn(13)],
        parliaments,
        []
      )
    ).toEqual(['1955', '2011', '2016'])
  })

  it('gives the year each Legislative Assembly term first sat', () => {
    const parliaments = [
      buildParliament(0, '1955-04-22'),
      buildParliament(1, '1965-12-08'),
    ]
    expect(
      buildMinistryChartYearLabels(
        [
          { ...buildColumn(0), legislativeAssemblyElectionYear: 1959 },
          { ...buildColumn(0), legislativeAssemblyElectionYear: 1963 },
          buildColumn(1),
        ],
        parliaments,
        LEGISLATIVE_ASSEMBLIES
      )
    ).toEqual(['1959', '1963', '1965'])
  })

  it('reads columns whose Parliaments come later in the list', () => {
    const parliaments = [
      buildParliament(13, '2016-01-15'),
      buildParliament(12, '2011-10-10'),
      buildParliament(14, '2020-08-31'),
    ]
    expect(
      buildMinistryChartYearLabels(
        [buildColumn(12), buildColumn(13), buildColumn(14)],
        parliaments,
        []
      )
    ).toEqual(['2011', '2016', '2020'])
  })
})

describe('buildMinistryChartLanes', () => {
  it('orders listed roles first, then unlisted roles A to Z, then the blank role', () => {
    const lanes = buildMinistryChartLanes(
      [
        buildPageHolder('A Tan', [
          buildPrintedRange('2012-01-02', [
            '',
            'Zeta Role',
            'Alpha Role',
            MINISTER,
          ]),
          buildPrintedRange('2013-01-02', ['Senior Minister']),
        ]),
      ],
      PAGE_NAME
    )
    expect(lanes.map((lane) => lane.role)).toEqual([
      MINISTER,
      'Senior Minister',
      'Alpha Role',
      'Zeta Role',
      '',
    ])
    expect(lanes.map((lane) => lane.label)).toEqual([
      MINISTER,
      'Senior Minister',
      'Alpha Role',
      'Zeta Role',
      PAGE_NAME,
    ])
  })

  it('orders rows by first print, then by name', () => {
    const lanes = buildMinistryChartLanes(
      [
        buildPageHolder('C Ng', [buildPrintedRange('2014-01-02', [MINISTER])]),
        buildPageHolder('B Lim', [buildPrintedRange('2012-01-02', [MINISTER])]),
        buildPageHolder('A Tan', [buildPrintedRange('2012-01-02', [MINISTER])]),
      ],
      PAGE_NAME
    )
    expect(lanes).toHaveLength(1)
    expect(lanes[0].rows.map((row) => row.holder.name)).toEqual([
      'A Tan',
      'B Lim',
      'C Ng',
    ])
  })

  it('lists a holder’s ranges in a lane in print order', () => {
    const lanes = buildMinistryChartLanes(
      [
        buildPageHolder('A Tan', [
          buildPrintedRange('2015-01-02', [MINISTER]),
          buildPrintedRange('2012-01-02', [MINISTER]),
        ]),
      ],
      PAGE_NAME
    )
    expect(
      lanes[0].rows[0].chartRanges.map(
        (chartRange) => chartRange.range.first_print.sitting_date
      )
    ).toEqual(['2012-01-02', '2015-01-02'])
  })
})

describe('formatMinistryNoteRenameLine', () => {
  it('prints a year as in {year}', () => {
    expect(
      formatMinistryNoteRenameLine(
        buildIndexRename('Labour and Welfare', 'Labour', '1959')
      )
    ).toBe('Labour and Welfare was renamed Labour in 1959.')
  })

  it('prints a month as in {month} {year}', () => {
    expect(
      formatMinistryNoteRenameLine(
        buildIndexRename(
          'Environment',
          'Environment and Water Resources',
          '2004-09'
        )
      )
    ).toBe(
      'Environment was renamed Environment and Water Resources in September 2004.'
    )
  })

  it('prints a full date as on {day} {month} {year}', () => {
    expect(
      formatMinistryNoteRenameLine(
        buildIndexRename(
          'Environment and Water Resources',
          'Sustainability and the Environment',
          '2020-07-27'
        )
      )
    ).toBe(
      'Environment and Water Resources was renamed Sustainability and the Environment on 27 July 2020.'
    )
  })
})

describe('formatMinistryNoteMarkerName', () => {
  it('carries the number and the entry name', () => {
    expect(
      formatMinistryNoteMarkerName(2, 'Sustainability and the Environment')
    ).toBe('Note 2: earlier names of Sustainability and the Environment')
  })
})

describe('getMinistrySourceReportSlug', () => {
  it('reads the report slug of a source on this site', () => {
    expect(
      getMinistrySourceReportSlug(
        'https://openhansard.sg/reports/00069385-ZZ.00057429-ZZ_1%23id009_19790323_S0002_T00041-bill'
      )
    ).toBe('00069385-ZZ.00057429-ZZ_1#id009_19790323_S0002_T00041-bill')
  })

  it('answers null for a source on another site', () => {
    expect(
      getMinistrySourceReportSlug(
        'https://www.mse.gov.sg/about-us/our-history/'
      )
    ).toBeNull()
  })
})

describe('getMinistryFootnotes', () => {
  const rename = buildIndexRename('Labour', 'Manpower', '1998-04-01')

  it('numbers only entries with renames, in the order they sit on the page', () => {
    const response = buildMinistriesResponse({
      ministries: [
        buildIndexEntry('Finance', []),
        buildIndexEntry('Manpower', [rename]),
        buildIndexEntry('Transport', [rename]),
      ],
      portfolios: [buildIndexEntry('Trade Relations', [rename])],
      former_ministries: [buildIndexEntry('Communications', [rename])],
    })
    expect(
      getMinistryFootnotes(response).map((footnote) => [
        footnote.number,
        footnote.entry.name,
      ])
    ).toEqual([
      [1, 'Manpower'],
      [2, 'Transport'],
      [3, 'Trade Relations'],
      [4, 'Communications'],
    ])
  })

  it('returns nothing when no entry has a rename', () => {
    expect(
      getMinistryFootnotes(
        buildMinistriesResponse({
          ministries: [buildIndexEntry('Finance', [])],
        })
      )
    ).toEqual([])
  })
})
