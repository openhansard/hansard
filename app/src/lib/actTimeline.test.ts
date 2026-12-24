import type {
  ActEntryBillData,
  ActEntryData,
  ActEntryLinkedBillData,
  ActEntryReportData,
} from '@/api/acts/getAct'
import type { SelectCommitteeReportData } from '@/api/reports/getReport'
import { ActEventKind } from '@/constants/acts/enums'
import { ActHistoryEntryKind, BillStage } from '@/constants/bills/enums'
import { ReportType } from '@/constants/reports/enums'
import type { ActEvent } from '@/lib/actTimeline'
import {
  countActEventsByKind,
  findOriginalEntryOrdinal,
  formatOtherActCount,
  formatOtherActCountShort,
  getActEventsNewestFirst,
  getActGroupsNewestFirst,
  getAvailableActEventKinds,
  getBillGroupHeading,
  getReportLabels,
  isEntryBackdated,
  isReadingNamedByTitle,
  parseActEventTab,
} from '@/lib/actTimeline'
import { describe, expect, it } from 'vitest'

function buildReport(
  sittingDate: string,
  stages: BillStage[],
  slug = `bill-${sittingDate}`,
  title = 'STRATEGIC GOODS (CONTROL) BILL'
): ActEntryReportData {
  return {
    report_slug: slug,
    title,
    subtitle: '',
    report_type: ReportType.BILL,
    sitting_date: sittingDate,
    stages,
  }
}

function buildSelectCommitteeReport(
  parliamentReportId: number,
  presentationDate: string
): SelectCommitteeReportData {
  return {
    parliament_report_id: parliamentReportId,
    presentation_date: presentationDate,
    pdf_url: `https://example.test/report-${parliamentReportId}.pdf`,
  }
}

function buildEntry(
  ordinal: number,
  printedTitle: string,
  options: {
    kind?: ActHistoryEntryKind
    commencementDate?: string | null
    reports?: ActEntryReportData[]
    actCount?: number
    selectCommitteeReports?: SelectCommitteeReportData[]
    billTextUrl?: string | null
    lapsedBills?: ActEntryLinkedBillData[]
  } = {}
): ActEntryData {
  const reports = options.reports ?? []
  return {
    ordinal,
    kind: options.kind ?? ActHistoryEntryKind.ACT,
    printed_title: printedTitle,
    printed_law_number: `Act ${ordinal}`,
    printed_bill_number: null,
    first_reading_date: null,
    second_reading_date: null,
    third_reading_date: null,
    commencement_date:
      options.commencementDate === undefined
        ? '2003-01-01'
        : options.commencementDate,
    bill_link_source: null,
    bill:
      reports.length === 0
        ? null
        : {
            bill_key: `bill-${ordinal}`,
            title: 'Strategic Goods (Control) Bill',
            first_sitting_date: reports[0].sitting_date,
            last_sitting_date: reports[reports.length - 1].sitting_date,
            is_passed: true,
            bill_text_url: options.billTextUrl ?? null,
            act_count: options.actCount ?? 1,
            reports,
            select_committee_reports: options.selectCommitteeReports ?? [],
            lapsed_bills: options.lapsedBills ?? [],
          },
  }
}

function buildLapsedBill(
  reports: ActEntryReportData[],
  options: {
    billTextUrl?: string | null
    selectCommitteeReports?: SelectCommitteeReportData[]
  } = {}
): ActEntryLinkedBillData {
  return {
    bill_key: 'lapsed-bill',
    title: 'Strategic Goods (Control) Bill',
    first_sitting_date: reports[0].sitting_date,
    last_sitting_date: reports[reports.length - 1].sitting_date,
    is_passed: false,
    bill_text_url: options.billTextUrl ?? null,
    act_count: 0,
    reports,
    select_committee_reports: options.selectCommitteeReports ?? [],
  }
}

function listBills(...bills: (ActEntryBillData | null)[]): ActEntryBillData[] {
  return bills.filter((bill) => bill !== null)
}

function describeEvent(event: ActEvent): string {
  if ('selectCommitteeReport' in event) {
    return `select-committee ${event.selectCommitteeReport.parliament_report_id}`
  }
  return event.kind === ActEventKind.READING
    ? event.report.report_slug
    : `${event.kind} ${event.entry.ordinal}`
}

describe('getReportLabels', () => {
  it('names each reading the record names', () => {
    expect(
      getReportLabels([
        buildReport('2002-10-31', [BillStage.FIRST_READING]),
        buildReport('2002-11-25', [
          BillStage.SECOND_READING_ORDER,
          BillStage.SECOND_READING_AGREED,
          BillStage.THIRD_READING,
        ]),
      ])
    ).toEqual(['First reading', 'Second reading, Third reading'])
  })

  it('reads Debate for a report with no reading before a second reading opens', () => {
    expect(
      getReportLabels([
        buildReport('2020-11-03', [BillStage.FIRST_READING]),
        buildReport('2021-01-04', []),
        buildReport('2021-01-05', [
          BillStage.SECOND_READING_AGREED,
          BillStage.THIRD_READING,
        ]),
      ])
    ).toEqual(['First reading', 'Debate', 'Second reading, Third reading'])
  })

  it('reads Second reading continued after a second reading opens', () => {
    expect(
      getReportLabels([
        buildReport('2026-05-05', [BillStage.SECOND_READING_ORDER]),
        buildReport('2026-05-05', []),
        buildReport('2026-05-05', [
          BillStage.SECOND_READING_AGREED,
          BillStage.THIRD_READING,
        ]),
      ])
    ).toEqual([
      'Second reading',
      'Second reading continued',
      'Second reading continued, Third reading',
    ])
  })

  it("reads Third reading, then Third reading continued, for a reopened third reading (Women's Charter 1996)", () => {
    expect(
      getReportLabels([
        buildReport('1996-01-18', [BillStage.FIRST_READING]),
        buildReport('1996-05-02', [BillStage.SECOND_READING_ORDER]),
        buildReport('1996-08-27', [BillStage.THIRD_READING_ORDER]),
        buildReport('1996-08-27', [BillStage.THIRD_READING]),
      ])
    ).toEqual([
      'First reading',
      'Second reading',
      'Third reading',
      'Third reading continued',
    ])
  })

  it('reads Third reading continued for a later report with no third reading stage', () => {
    expect(
      getReportLabels([
        buildReport('1996-08-27', [BillStage.THIRD_READING_ORDER]),
        buildReport('1996-08-27', []),
      ])
    ).toEqual(['Third reading', 'Third reading continued'])
  })

  it('reads one Third reading label when the order and the passing line share a report', () => {
    expect(
      getReportLabels([
        buildReport('2002-11-25', [
          BillStage.THIRD_READING_ORDER,
          BillStage.THIRD_READING,
        ]),
        buildReport('2002-11-26', []),
      ])
    ).toEqual(['Third reading', 'Debate'])
  })

  it('reads Third reading, not Debate, for a lone third reading order (Abortion 1969)', () => {
    expect(
      getReportLabels([
        buildReport('1969-10-01', [BillStage.FIRST_READING]),
        buildReport('1969-11-04', [
          BillStage.SECOND_READING_ORDER,
          BillStage.SECOND_READING_AGREED,
        ]),
        buildReport('1969-12-23', [BillStage.THIRD_READING_ORDER]),
      ])
    ).toEqual(['First reading', 'Second reading', 'Third reading'])
  })

  it('reads Appendix for a report whose printed title begins APPENDIX and names no reading', () => {
    expect(
      getReportLabels([
        buildReport('1969-12-23', [BillStage.THIRD_READING_ORDER]),
        buildReport(
          '1969-12-23',
          [],
          'appendix-1969-12-23',
          'APPENDIX - ABORTION BILL'
        ),
        buildReport('1969-12-24', [BillStage.THIRD_READING]),
      ])
    ).toEqual(['Third reading', 'Appendix', 'Third reading continued'])
  })
})

describe('isEntryBackdated', () => {
  it('is true when the Act is in force before its first debate', () => {
    const entry = buildEntry(1, 'Finance (Income Taxes) Act 2026', {
      commencementDate: '2025-05-01',
      reports: [buildReport('2026-09-08', [BillStage.FIRST_READING])],
    })
    expect(isEntryBackdated(entry)).toBe(true)
  })

  it('is false when the Act is in force after its debates', () => {
    const entry = buildEntry(1, 'Strategic Goods (Control) Act 2002', {
      commencementDate: '2003-01-01',
      reports: [buildReport('2002-10-31', [BillStage.FIRST_READING])],
    })
    expect(isEntryBackdated(entry)).toBe(false)
  })

  it('is false when no debate is on record', () => {
    const entry = buildEntry(1, 'Income Tax Ordinance 1947')
    expect(isEntryBackdated(entry)).toBe(false)
  })
})

describe('getActEventsNewestFirst', () => {
  it('lays every reading and In force date in one date order', () => {
    const entries = [
      buildEntry(1, 'Strategic Goods (Control) Act 2002', {
        commencementDate: '2003-01-01',
        reports: [
          buildReport('2002-10-31', [BillStage.FIRST_READING], 'first-2002'),
          buildReport('2002-11-25', [BillStage.THIRD_READING], 'third-2002'),
        ],
      }),
      buildEntry(2, 'International Enterprise Singapore Board Act 2003', {
        commencementDate: '2003-04-01',
        reports: [
          buildReport('2003-03-10', [BillStage.FIRST_READING], 'first-2003'),
        ],
      }),
    ]
    expect(getActEventsNewestFirst(entries, []).map(describeEvent)).toEqual([
      'in-force 2',
      'first-2003',
      'in-force 1',
      'third-2002',
      'first-2002',
    ])
  })

  it('puts a backdated In force below the readings, where its date falls', () => {
    const entries = [
      buildEntry(1, 'Finance (Income Taxes) Act 2026', {
        commencementDate: '2025-05-01',
        reports: [
          buildReport('2026-09-08', [BillStage.FIRST_READING], 'first'),
          buildReport('2026-10-06', [BillStage.THIRD_READING], 'third'),
        ],
      }),
    ]
    expect(getActEventsNewestFirst(entries, []).map(describeEvent)).toEqual([
      'third',
      'first',
      'in-force 1',
    ])
  })

  it('keeps an undated entry just above the entry before it in the record', () => {
    const entries = [
      buildEntry(1, 'First', { commencementDate: '1950-01-01' }),
      buildEntry(2, 'Parliamentary Resolution', {
        kind: ActHistoryEntryKind.SUBSIDIARY_LEGISLATION,
        commencementDate: null,
      }),
      buildEntry(3, 'Later', { commencementDate: '1990-01-01' }),
    ]
    expect(getActEventsNewestFirst(entries, []).map(describeEvent)).toEqual([
      'in-force 3',
      'in-force 2',
      'in-force 1',
    ])
  })

  it('puts In force above a reading on the same day, and the later of two same-day readings first', () => {
    const entries = [
      buildEntry(1, 'Cybersecurity Act 2018', {
        commencementDate: '2018-02-05',
        reports: [
          buildReport('2018-02-05', [BillStage.SECOND_READING_ORDER], 'opens'),
          buildReport('2018-02-05', [BillStage.THIRD_READING], 'closes'),
        ],
      }),
    ]
    expect(getActEventsNewestFirst(entries, []).map(describeEvent)).toEqual([
      'in-force 1',
      'closes',
      'opens',
    ])
  })

  it('marks only the newest reading of a Bill', () => {
    const entries = [
      buildEntry(1, 'Strategic Goods (Control) Act 2002', {
        reports: [
          buildReport('2002-10-31', [BillStage.FIRST_READING], 'first'),
          buildReport('2002-11-25', [BillStage.THIRD_READING], 'third'),
        ],
      }),
    ]
    const newestReadings = getActEventsNewestFirst(entries, [])
      .filter((event) => 'isNewestReading' in event && event.isNewestReading)
      .map(describeEvent)
    expect(newestReadings).toEqual(['third'])
  })

  it('puts a Select Committee report between the readings it falls between', () => {
    const entries = [
      buildEntry(1, "Women's Charter Act 1996", {
        commencementDate: '1997-01-01',
        reports: [
          buildReport('1996-01-18', [BillStage.FIRST_READING], 'first'),
          buildReport('1996-05-02', [BillStage.SECOND_READING_ORDER], 'second'),
          buildReport(
            '1996-08-27',
            [BillStage.THIRD_READING_ORDER],
            'third-order'
          ),
          buildReport('1996-08-27', [BillStage.THIRD_READING], 'third-pass'),
        ],
        selectCommitteeReports: [buildSelectCommitteeReport(336, '1996-08-15')],
      }),
    ]
    const events = getActEventsNewestFirst(entries, [])
    expect(events.map(describeEvent)).toEqual([
      'in-force 1',
      'third-pass',
      'third-order',
      'select-committee 336',
      'second',
      'first',
    ])
    expect(
      events
        .filter((event) => 'label' in event)
        .map((event) => ('label' in event ? event.label : ''))
        .slice(0, 2)
    ).toEqual(['Third reading continued', 'Third reading'])
  })

  it('puts a reading above a Select Committee report on the same date', () => {
    const entries = [
      buildEntry(1, 'Abortion Act 1969', {
        commencementDate: '1970-01-01',
        reports: [
          buildReport('1969-10-01', [BillStage.FIRST_READING], 'first'),
          buildReport(
            '1969-11-04',
            [BillStage.SECOND_READING_ORDER, BillStage.SECOND_READING_AGREED],
            'second'
          ),
          buildReport('1969-12-23', [BillStage.THIRD_READING_ORDER], 'third'),
        ],
        selectCommitteeReports: [buildSelectCommitteeReport(12, '1969-12-23')],
      }),
    ]
    const events = getActEventsNewestFirst(entries, [])
    expect(events.map(describeEvent).slice(0, 3)).toEqual([
      'in-force 1',
      'third',
      'select-committee 12',
    ])
    const third = events.find(
      (event) => 'report' in event && event.report.report_slug === 'third'
    )
    expect(third && 'label' in third ? third.label : null).toBe('Third reading')
  })

  it('keeps isNewestReading on the newest Hansard reading', () => {
    const entries = [
      buildEntry(1, 'Strategic Goods (Control) Act 2002', {
        reports: [
          buildReport('2002-10-31', [BillStage.FIRST_READING], 'first'),
          buildReport('2002-11-25', [BillStage.THIRD_READING], 'third'),
        ],
        selectCommitteeReports: [buildSelectCommitteeReport(336, '2003-01-15')],
      }),
    ]
    const newestReadings = getActEventsNewestFirst(entries, [])
      .filter((event) => 'isNewestReading' in event && event.isNewestReading)
      .map(describeEvent)
    expect(newestReadings).toEqual(['third'])
  })

  it('shows the readings of the Bill linked to an Act with no history', () => {
    const { bill } = buildEntry(1, 'Good Samaritan Food Donation Act 2024', {
      reports: [
        buildReport('2024-10-14', [BillStage.FIRST_READING], 'first'),
        buildReport(
          '2024-11-12',
          [BillStage.SECOND_READING_AGREED, BillStage.THIRD_READING],
          'second-third'
        ),
      ],
    })
    const events = getActEventsNewestFirst([], listBills(bill))
    expect(events.map(describeEvent)).toEqual(['second-third', 'first'])
    expect(countActEventsByKind(events)).toEqual({
      [ActEventKind.READING]: 2,
      [ActEventKind.IN_FORCE]: 0,
      [ActEventKind.REVISED_EDITION]: 0,
    })
  })
})

describe('event kind filter', () => {
  const entries = [
    buildEntry(1, 'Strategic Goods (Control) Act 2002', {
      reports: [buildReport('2002-10-31', [BillStage.FIRST_READING])],
    }),
    buildEntry(2, 'Strategic Goods (Control) Act 2002', {
      kind: ActHistoryEntryKind.REVISED_EDITION,
      commencementDate: '2021-12-31',
    }),
  ]
  const counts = countActEventsByKind(getActEventsNewestFirst(entries, []))
  const availableKinds = getAvailableActEventKinds(counts)

  it('counts each kind and offers only the kinds the Act has', () => {
    expect(counts).toEqual({
      [ActEventKind.READING]: 1,
      [ActEventKind.IN_FORCE]: 1,
      [ActEventKind.REVISED_EDITION]: 1,
    })
    expect(availableKinds).toEqual([
      ActEventKind.READING,
      ActEventKind.IN_FORCE,
      ActEventKind.REVISED_EDITION,
    ])
  })

  it('counts a Select Committee report as a reading and adds no kind', () => {
    const selectCommitteeEvents = getActEventsNewestFirst(
      [
        buildEntry(1, 'Strategic Goods (Control) Act 2002', {
          reports: [
            buildReport('2002-10-31', [BillStage.FIRST_READING]),
            buildReport('2002-11-25', [BillStage.THIRD_READING]),
          ],
          selectCommitteeReports: [
            buildSelectCommitteeReport(336, '2002-11-01'),
          ],
        }),
      ],
      []
    )
    const selectCommitteeCounts = countActEventsByKind(selectCommitteeEvents)
    expect(selectCommitteeCounts).toEqual({
      [ActEventKind.READING]: 3,
      [ActEventKind.IN_FORCE]: 1,
      [ActEventKind.REVISED_EDITION]: 0,
    })
    expect(getAvailableActEventKinds(selectCommitteeCounts)).toEqual([
      ActEventKind.READING,
      ActEventKind.IN_FORCE,
    ])
  })

  it('opens All events when the address names no kind, an unknown one or several', () => {
    expect(parseActEventTab(undefined, availableKinds)).toBe('all')
    expect(parseActEventTab('nonsense', availableKinds)).toBe('all')
    expect(parseActEventTab('', availableKinds)).toBe('all')
    expect(parseActEventTab('reading,in-force', availableKinds)).toBe('all')
  })

  it('opens the tab the address names, and In force for the old "legislation"', () => {
    expect(parseActEventTab('reading', availableKinds)).toBe(
      ActEventKind.READING
    )
    expect(parseActEventTab('revised-edition', availableKinds)).toBe(
      ActEventKind.REVISED_EDITION
    )
    expect(parseActEventTab('legislation', availableKinds)).toBe(
      ActEventKind.IN_FORCE
    )
  })

  it('opens All events for a kind the Act has none of', () => {
    expect(
      parseActEventTab('revised-edition', [
        ActEventKind.READING,
        ActEventKind.IN_FORCE,
      ])
    ).toBe('all')
  })
})

describe('getActGroupsNewestFirst', () => {
  it('puts each entry first with its readings newest first', () => {
    const groups = getActGroupsNewestFirst(
      [
        buildEntry(1, 'Strategic Goods (Control) Act 2002', {
          commencementDate: '2003-01-01',
          reports: [
            buildReport('2002-10-31', [BillStage.FIRST_READING], 'first'),
            buildReport('2002-11-25', [BillStage.THIRD_READING], 'third'),
          ],
        }),
        buildEntry(2, 'Strategic Goods (Control) Act 2002', {
          kind: ActHistoryEntryKind.REVISED_EDITION,
          commencementDate: '2021-12-31',
        }),
      ],
      []
    )
    expect(
      groups.map(({ entry, readings }) => [
        entry?.ordinal,
        readings.map(describeEvent),
      ])
    ).toEqual([
      [2, []],
      [1, ['third', 'first']],
    ])
  })

  it('keeps a backdated entry above its readings', () => {
    const groups = getActGroupsNewestFirst(
      [
        buildEntry(1, 'Strategic Goods (Control) Act 2002', {
          commencementDate: '2002-01-01',
          reports: [buildReport('2002-10-31', [BillStage.FIRST_READING], 'a')],
        }),
      ],
      []
    )
    expect(groups.map(({ entry }) => entry?.ordinal)).toEqual([1])
    expect(groups[0].readings.map(describeEvent)).toEqual(['a'])
  })

  it('puts the later of two entries on one day first, and an undated entry after the entry before it', () => {
    const groups = getActGroupsNewestFirst(
      [
        buildEntry(1, 'A Act 2001', { commencementDate: '2003-01-01' }),
        buildEntry(2, 'B Act 2002', { commencementDate: '2003-01-01' }),
        buildEntry(3, 'C Act 2003', { commencementDate: null }),
      ],
      []
    )
    expect(groups.map(({ entry }) => entry?.ordinal)).toEqual([3, 2, 1])
  })

  it('groups the readings of the Bill linked to an Act with no history', () => {
    const { bill } = buildEntry(1, 'Good Samaritan Food Donation Act 2024', {
      reports: [
        buildReport('2024-10-14', [BillStage.FIRST_READING], 'first'),
        buildReport('2024-11-12', [BillStage.THIRD_READING], 'third'),
      ],
    })
    const groups = getActGroupsNewestFirst([], listBills(bill))
    expect(
      groups.map(({ entry, readings }) => [entry, readings.map(describeEvent)])
    ).toEqual([[null, ['third', 'first']]])
  })

  it('puts the In force entry of an old Act below its later amendment Bills', () => {
    const amendment = buildEntry(1, 'Accountants (Amendment) Act', {
      reports: [
        buildReport('1971-12-02', [BillStage.FIRST_READING], 'first'),
        buildReport('1972-03-07', [BillStage.THIRD_READING], 'third'),
      ],
    })
    const groups = getActGroupsNewestFirst(
      [buildEntry(1, 'Accountants Act', { commencementDate: '1963-12-13' })],
      listBills(amendment.bill)
    )
    expect(
      groups.map(({ entry, readings }) => [
        entry?.commencement_date,
        readings.map(describeEvent),
      ])
    ).toEqual([
      [undefined, ['third', 'first']],
      ['1963-12-13', []],
    ])
  })

  it('keeps two overlapping Bills apart, the one read last first', () => {
    const older = buildEntry(1, 'Merchant Shipping Act', {
      reports: [
        buildReport('1980-03-01', [BillStage.FIRST_READING], 'older-first'),
        buildReport('1980-07-01', [BillStage.THIRD_READING], 'older-third'),
      ],
    })
    const newer = buildEntry(2, 'Merchant Shipping Act', {
      reports: [
        buildReport('1980-05-01', [BillStage.FIRST_READING], 'newer-first'),
        buildReport('1980-09-01', [BillStage.THIRD_READING], 'newer-third'),
      ],
    })
    const groups = getActGroupsNewestFirst(
      [],
      listBills(newer.bill, older.bill)
    )
    expect(groups.map(({ readings }) => readings.map(describeEvent))).toEqual([
      ['newer-third', 'newer-first'],
      ['older-third', 'older-first'],
    ])
  })
})

describe('getBillGroupHeading', () => {
  it('takes the later reading of the last day, not an appendix or a budget debate', () => {
    const { bill } = buildEntry(1, 'Supply Act 1998', {
      reports: [
        buildReport('1998-02-27', [BillStage.FIRST_READING], 'first'),
        buildReport(
          '1998-03-20',
          [BillStage.SECOND_READING_ORDER, BillStage.THIRD_READING],
          'third'
        ),
        buildReport('1998-03-20', [], 'budget', 'BUDGET, MINISTRY OF LAW'),
        buildReport('1998-03-20', [], 'appendix', 'APPENDIX - BUDGET'),
      ],
    })
    const [{ readings }] = getActGroupsNewestFirst([], listBills(bill))
    expect(getBillGroupHeading(readings)).toEqual({
      date: '1998-03-20',
      label: 'Third reading',
    })
  })
})

describe('isReadingNamedByTitle', () => {
  function listTitledSlugs(entries: ActEntryData[], bills: ActEntryBillData[]) {
    return getActGroupsNewestFirst(entries, bills)
      .flatMap(({ readings }) => readings)
      .flatMap((reading) =>
        'report' in reading && isReadingNamedByTitle(reading)
          ? [reading.report.report_slug]
          : []
      )
  }
  const entry = buildEntry(1, 'Supply Act 1998', {
    commencementDate: '1998-04-01',
    reports: [
      buildReport('1998-02-27', [BillStage.FIRST_READING], 'first'),
      buildReport('1998-03-11', [], 'budget', 'BUDGET, MINISTRY OF LAW'),
    ],
  })

  it('is true of a budget debate under a Bill with no entry', () => {
    expect(listTitledSlugs([], listBills(entry.bill))).toEqual(['budget'])
  })

  it('is true of a budget debate under an entry', () => {
    expect(listTitledSlugs([entry], [])).toEqual(['budget'])
  })

  it('is false of an appendix that carries the title of the Bill', () => {
    const bills = listBills(entry.bill).map((bill) => ({
      ...bill,
      title: 'JUDICIAL COMMITTEE BILL',
      reports: [
        buildReport(
          '1989-04-07',
          [],
          'a',
          'APPENDIX - JUDICIAL COMMITTEE BILL'
        ),
      ],
    }))
    expect(listTitledSlugs([], bills)).toEqual([])
  })
})

describe('findOriginalEntryOrdinal', () => {
  it('finds the earliest law with the Act name, as an Ordinance', () => {
    const entries = [
      buildEntry(1, 'Income Tax Ordinance 1947', {
        kind: ActHistoryEntryKind.ORDINANCE,
        commencementDate: '1948-01-01',
      }),
      buildEntry(2, 'Income Tax (Amendment) Ordinance 1948', {
        kind: ActHistoryEntryKind.ORDINANCE,
        commencementDate: '1948-01-01',
      }),
    ]
    expect(findOriginalEntryOrdinal('Income Tax Act 1947', entries)).toBe(1)
  })

  it('skips a first entry that is another law', () => {
    const entries = [
      buildEntry(1, 'Supreme Court of Judicature (Amendment) Act 2019', {
        commencementDate: '2021-01-02',
        reports: [buildReport('2019-10-07', [BillStage.FIRST_READING])],
      }),
      buildEntry(2, 'Payment Services Act 2019', {
        commencementDate: '2020-01-28',
        reports: [buildReport('2018-11-19', [BillStage.FIRST_READING])],
      }),
    ]
    expect(findOriginalEntryOrdinal('Payment Services Act 2019', entries)).toBe(
      2
    )
  })

  it('never tags a Revised Edition', () => {
    const entries = [
      buildEntry(1, 'Geographical Indications Act 2014', {
        kind: ActHistoryEntryKind.REVISED_EDITION,
        commencementDate: '2021-12-31',
      }),
    ]
    expect(
      findOriginalEntryOrdinal('Geographical Indications Act 2014', entries)
    ).toBeNull()
  })

  it('reads the chapter, punctuation and a leading The as the same name', () => {
    const entries = [
      buildEntry(1, 'The Wills Act, 1838', {
        kind: ActHistoryEntryKind.OTHER,
        commencementDate: '1838-01-01',
      }),
    ]
    expect(findOriginalEntryOrdinal('Wills Act 1838', entries)).toBe(1)
  })
})

describe('formatOtherActCount', () => {
  it('counts the other Acts a Bill changed', () => {
    expect(formatOtherActCount(104)).toBe('Also changed 103 other Acts')
    expect(formatOtherActCount(2)).toBe('Also changed 1 other Act')
  })

  it('says nothing when the Bill changed this Act alone', () => {
    expect(formatOtherActCount(1)).toBeNull()
  })
})

describe('formatOtherActCountShort', () => {
  it('gives a short label and the full sentence for a tooltip', () => {
    expect(formatOtherActCountShort(13)).toEqual({
      label: '+12 Acts',
      note: 'This Bill also changed 12 other Acts.',
    })
    expect(formatOtherActCountShort(2)).toEqual({
      label: '+1 Act',
      note: 'This Bill also changed 1 other Act.',
    })
  })

  it('says nothing when the Bill changed this Act alone', () => {
    expect(formatOtherActCountShort(1)).toBeNull()
  })
})

describe('a Bill that lapsed', () => {
  const lapsedReports = [
    buildReport('1990-01-15', [BillStage.FIRST_READING], 'lapsed-1'),
    buildReport('1990-02-22', [BillStage.SECOND_READING_ORDER], 'lapsed-2'),
    buildReport('1990-02-23', [], 'lapsed-3'),
  ]
  const passedReports = [
    buildReport('1990-06-12', [BillStage.FIRST_READING], 'passed-1'),
    buildReport('1990-11-09', [BillStage.THIRD_READING], 'passed-2'),
  ]

  function buildEntryWithLapsedBill(
    lapsedBill: ActEntryLinkedBillData = buildLapsedBill(lapsedReports, {
      billTextUrl: 'https://example.test/lapsed',
    })
  ): ActEntryData {
    return buildEntry(1, 'Maintenance of Religious Harmony Act 1990', {
      commencementDate: '1992-03-31',
      reports: passedReports,
      billTextUrl: 'https://example.test/passed',
      lapsedBills: [lapsedBill],
    })
  }

  it('gives each of its readings a dated row, in date order with everything else', () => {
    const events = getActEventsNewestFirst([buildEntryWithLapsedBill()], [])
    expect(events.map(describeEvent)).toEqual([
      'in-force 1',
      'passed-2',
      'passed-1',
      'lapsed-3',
      'lapsed-2',
      'lapsed-1',
    ])
  })

  it('puts its readings in one group, below the Act it came back as', () => {
    const groups = getActGroupsNewestFirst([buildEntryWithLapsedBill()], [])
    expect(
      groups.map((group) => [
        group.entry?.ordinal ?? null,
        group.readings.length,
      ])
    ).toEqual([
      [1, 2],
      [null, 3],
    ])
  })

  it('marks only its newest row, and gives it no other-Acts note', () => {
    const events = getActEventsNewestFirst([buildEntryWithLapsedBill()], [])
    const lapsedEvents = events.filter(
      (event) =>
        'report' in event && event.report.report_slug.startsWith('lapsed')
    )
    expect(
      lapsedEvents.map((event) =>
        'report' in event
          ? [
              event.report.report_slug,
              event.isLapsedBillNewest,
              event.isNewestReading,
            ]
          : null
      )
    ).toEqual([
      ['lapsed-3', true, false],
      ['lapsed-2', false, false],
      ['lapsed-1', false, false],
    ])
  })

  it('marks a Select Committee report that is its newest row', () => {
    const events = getActEventsNewestFirst(
      [
        buildEntryWithLapsedBill(
          buildLapsedBill(lapsedReports, {
            selectCommitteeReports: [
              buildSelectCommitteeReport(286, '1990-08-16'),
            ],
          })
        ),
      ],
      []
    )
    const marked = events.filter(
      (event) => 'isLapsedBillNewest' in event && event.isLapsedBillNewest
    )
    expect(marked.map(describeEvent)).toEqual(['select-committee 286'])
  })

  it('keeps each Bill text link on its own first reading', () => {
    const events = getActEventsNewestFirst([buildEntryWithLapsedBill()], [])
    expect(
      events.flatMap((event) =>
        'report' in event && event.billTextUrl !== null
          ? [[event.report.report_slug, event.billTextUrl]]
          : []
      )
    ).toEqual([
      ['passed-1', 'https://example.test/passed'],
      ['lapsed-1', 'https://example.test/lapsed'],
    ])
  })

  it('reads Debate on its first row when no first reading is stored, and gives that row no link', () => {
    const lapsedBill = buildLapsedBill(
      [buildReport('1986-03-10', [], 'lapsed-only')],
      { billTextUrl: 'https://example.test/lapsed' }
    )
    const events = getActEventsNewestFirst(
      [buildEntryWithLapsedBill(lapsedBill)],
      []
    )
    const row = events.find(
      (event) => 'report' in event && event.report.report_slug === 'lapsed-only'
    )
    expect(row).toMatchObject({ label: 'Debate', billTextUrl: null })
  })

  it('counts its readings under Readings, and the Select Committee report too', () => {
    const events = getActEventsNewestFirst(
      [
        buildEntryWithLapsedBill(
          buildLapsedBill(lapsedReports, {
            selectCommitteeReports: [
              buildSelectCommitteeReport(286, '1990-08-16'),
            ],
          })
        ),
      ],
      []
    )
    expect(countActEventsByKind(events)[ActEventKind.READING]).toBe(6)
  })

  it('travels with a Bill linked to the Act itself', () => {
    const passedBill = buildEntry(1, 'x', { reports: passedReports }).bill
    if (passedBill === null) throw new Error('no Bill')
    const events = getActEventsNewestFirst(
      [],
      [{ ...passedBill, lapsed_bills: [buildLapsedBill(lapsedReports)] }]
    )
    expect(events.map(describeEvent)).toEqual([
      'passed-2',
      'passed-1',
      'lapsed-3',
      'lapsed-2',
      'lapsed-1',
    ])
  })

  it('reads an answer cached before the lapsed_bills field as a Bill with none', () => {
    const passedBill = buildEntry(1, 'x', { reports: passedReports }).bill
    if (passedBill === null) throw new Error('no Bill')
    Reflect.deleteProperty(passedBill, 'lapsed_bills')
    expect(
      getActEventsNewestFirst([], [passedBill]).map(describeEvent)
    ).toEqual(['passed-2', 'passed-1'])
  })

  it('leaves the backdated reading to the Bill that passed', () => {
    const entry = buildEntry(1, 'Industrial Relations Act', {
      commencementDate: '1972-07-01',
      reports: [buildReport('1972-10-10', [BillStage.FIRST_READING])],
      lapsedBills: [
        buildLapsedBill([buildReport('1972-06-05', [BillStage.FIRST_READING])]),
      ],
    })
    expect(isEntryBackdated(entry)).toBe(true)
  })
})
