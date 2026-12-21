import type { GetActResponse } from '@/api/acts/getAct'
import type {
  ReportBillActData,
  ReportBillData,
  ReportLinkedBillData,
  SelectCommitteeReportData,
} from '@/api/reports/getReport'
import { BillStage } from '@/constants/bills/enums'
import {
  findBillEntry,
  findTimelineAct,
  formatChangedActCount,
  getBillTimelineReadings,
  getBillTimelineRows,
  getTimelineBill,
  getTimelineOtherActs,
  isTimelineShown,
} from '@/lib/billTimeline'
import { describe, expect, it } from 'vitest'

function buildAct(
  ssoCode: string,
  title: string,
  isMade = false
): ReportBillActData {
  return { sso_code: ssoCode, title, is_made_by_bill: isMade }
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

function buildBill(
  acts: ReportBillActData[],
  reportSlugs: string[] = ['r1'],
  selectCommitteeReports: SelectCommitteeReportData[] = []
): ReportBillData {
  return {
    title: 'Some Bill',
    bill_text_url: null,
    report_part: null,
    acts,
    reports: reportSlugs.map((slug) => ({
      report_slug: slug,
      title: 'SOME BILL',
      sitting_date: `2024-01-0${slug.slice(1)}`,
      stages: [BillStage.SECOND_READING_AGREED],
    })),
    select_committee_reports: selectCommitteeReports,
    passed_bill: null,
    lapsed_bills: [],
  }
}

describe('isTimelineShown', () => {
  it('shows for a Bill that changed any Act, even with no lead Act', () => {
    const bill = buildBill([
      buildAct('A', 'Alpha Act'),
      buildAct('B', 'Beta Act'),
    ])
    expect(isTimelineShown(bill)).toBe(true)
  })

  it('shows for a Bill with more than one report and no Acts', () => {
    expect(isTimelineShown(buildBill([], ['r1', 'r2']))).toBe(true)
  })

  it('hides for a Bill with one report and no Acts', () => {
    expect(isTimelineShown(buildBill([]))).toBe(false)
  })

  it('shows for one reading plus one Select Committee report and no Acts', () => {
    const bill = buildBill(
      [],
      ['r1'],
      [buildSelectCommitteeReport(336, '2024-01-02')]
    )
    expect(isTimelineShown(bill)).toBe(true)
  })
})

describe('getBillTimelineReadings', () => {
  it('lists the Bill readings oldest first', () => {
    const rows = getBillTimelineReadings(buildBill([], ['r3', 'r1', 'r2']))
    expect(
      rows.map((row) => ('reportSlug' in row ? row.reportSlug : null))
    ).toEqual(['r1', 'r2', 'r3'])
  })

  it('places a Select Committee report dated between two readings between them', () => {
    const rows = getBillTimelineReadings(
      buildBill(
        [],
        ['r1', 'r3'],
        [buildSelectCommitteeReport(336, '2024-01-02')]
      )
    )
    expect(
      rows.map((row) =>
        'reportSlug' in row ? row.reportSlug : row.parliamentReportId
      )
    ).toEqual(['r1', 336, 'r3'])
  })

  it('puts a Select Committee row before a reading on the same date and keeps the reading label', () => {
    const rows = getBillTimelineReadings(
      buildBill(
        [],
        ['r1', 'r2'],
        [buildSelectCommitteeReport(336, '2024-01-02')]
      )
    )
    expect(
      rows.map((row) =>
        'reportSlug' in row ? row.reportSlug : row.parliamentReportId
      )
    ).toEqual(['r1', 336, 'r2'])
    expect(rows[2]).toMatchObject({ reportSlug: 'r2', label: 'Second reading' })
  })

  it('maps a Select Committee report from the response fields', () => {
    const rows = getBillTimelineReadings(
      buildBill([], [], [buildSelectCommitteeReport(336, '2024-01-02')])
    )
    expect(rows).toEqual([
      {
        parliamentReportId: 336,
        presentationDate: '2024-01-02',
        pdfUrl: 'https://example.test/report-336.pdf',
      },
    ])
  })

  it("orders the Women's Charter 1996 Timeline with the Select Committee row before the third reading", () => {
    const bill: ReportBillData = {
      title: "Women's Charter (Amendment) Bill",
      bill_text_url: null,
      report_part: null,
      acts: [],
      passed_bill: null,
      lapsed_bills: [],
      select_committee_reports: [buildSelectCommitteeReport(100, '1996-08-15')],
      reports: [
        {
          report_slug: 'w1',
          title: "WOMEN'S CHARTER (AMENDMENT) BILL",
          sitting_date: '1996-01-18',
          stages: [BillStage.FIRST_READING],
        },
        {
          report_slug: 'w2',
          title: "WOMEN'S CHARTER (AMENDMENT) BILL",
          sitting_date: '1996-05-02',
          stages: [BillStage.SECOND_READING_ORDER],
        },
        {
          report_slug: 'w3',
          title: "WOMEN'S CHARTER (AMENDMENT) BILL",
          sitting_date: '1996-08-27',
          stages: [BillStage.THIRD_READING_ORDER],
        },
        {
          report_slug: 'w4',
          title: "WOMEN'S CHARTER (AMENDMENT) BILL",
          sitting_date: '1996-08-27',
          stages: [BillStage.THIRD_READING],
        },
      ],
    }
    expect(
      getBillTimelineReadings(bill).map((row) =>
        'reportSlug' in row ? row.label : 'Select Committee report'
      )
    ).toEqual([
      'First reading',
      'Second reading',
      'Select Committee report',
      'Third reading',
      'Third reading continued',
    ])
  })
})

describe('getTimelineOtherActs', () => {
  const bill = buildBill([
    buildAct('C', 'charter Act'),
    buildAct('A', 'Alpha Act'),
    buildAct('B', 'Beta Act'),
  ])

  it('drops the lead Act and sorts the rest by title', () => {
    const others = getTimelineOtherActs(bill, bill.acts[1])
    expect(others.map((act) => act.sso_code)).toEqual(['B', 'C'])
  })

  it('keeps every Act when there is no lead Act', () => {
    expect(getTimelineOtherActs(bill, null)).toHaveLength(3)
  })
})

describe('formatChangedActCount', () => {
  it('words one and many', () => {
    expect(formatChangedActCount(1)).toBe('Changed 1 Act')
    expect(formatChangedActCount(1234)).toBe('Changed 1,234 Acts')
  })
})

describe('findBillEntry', () => {
  function buildEntry(ordinal: number, reportSlug: string | null) {
    return {
      ordinal,
      commencement_date: `2020-01-0${ordinal}`,
      bill:
        reportSlug === null ? null : { reports: [{ report_slug: reportSlug }] },
    }
  }

  it('finds the entry whose Bill has a reading on this Bill', () => {
    const act = {
      entries: [buildEntry(1, 'other'), buildEntry(2, 'r1')],
    } as unknown as GetActResponse
    expect(findBillEntry(act, buildBill([]))?.ordinal).toBe(2)
  })

  it('returns null when no entry matches', () => {
    const act = {
      entries: [buildEntry(1, null)],
    } as unknown as GetActResponse
    expect(findBillEntry(act, buildBill([]))).toBeNull()
  })
})

describe('findTimelineAct', () => {
  function buildTitledBill(title: string, acts: ReportBillActData[]) {
    return { ...buildBill(acts), title }
  }

  const acts = [
    buildAct('CPC2010', 'Criminal Procedure Code 2010'),
    buildAct('EA1893', 'Evidence Act 1893'),
    buildAct('PC1871', 'Penal Code 1871'),
    buildAct('WC1961', 'Women\u2019s Charter 1961'),
    buildAct('SCJA1969', 'Supreme Court of Judicature Act 1969'),
    buildAct('JSO1878', 'Jewish Synagogue Ordinance 1878'),
  ]

  it('matches a law that ends in Code', () => {
    const bill = buildTitledBill('Penal Code (Amendment) Bill', acts)
    expect(findTimelineAct(bill)?.sso_code).toBe('PC1871')
  })

  it('matches a law that ends in Charter, in capitals', () => {
    const bill = buildTitledBill('WOMEN\u2019S CHARTER (AMENDMENT) BILL', acts)
    expect(findTimelineAct(bill)?.sso_code).toBe('WC1961')
  })

  it('still matches a law that ends in Act', () => {
    const bill = buildTitledBill(
      'Supreme Court of Judicature (Amendment) Bill',
      acts
    )
    expect(findTimelineAct(bill)?.sso_code).toBe('SCJA1969')
  })

  it('matches an Ordinance', () => {
    const bill = buildTitledBill('Jewish Synagogue (Amendment) Bill', acts)
    expect(findTimelineAct(bill)?.sso_code).toBe('JSO1878')
  })

  it('names no Act when the title names none of several', () => {
    const bill = buildTitledBill(
      'Criminal Law (Miscellaneous Amendments) Bill',
      acts
    )
    expect(findTimelineAct(bill)).toBeNull()
  })
})

describe('a Bill that lapsed', () => {
  function buildLinkedBill(
    reports: { slug: string; date: string; stages: BillStage[] }[],
    billTextUrl: string | null,
    acts: ReportBillActData[] = []
  ): ReportLinkedBillData {
    return {
      title: 'Some Bill',
      bill_text_url: billTextUrl,
      acts,
      select_committee_reports: [],
      reports: reports.map((report) => ({
        report_slug: report.slug,
        title: 'SOME BILL',
        sitting_date: report.date,
        stages: report.stages,
      })),
    }
  }

  const lapsedBill = buildLinkedBill(
    [
      { slug: 'l1', date: '1990-01-15', stages: [BillStage.FIRST_READING] },
      {
        slug: 'l2',
        date: '1990-02-22',
        stages: [BillStage.SECOND_READING_ORDER],
      },
    ],
    'https://example.test/lapsed'
  )
  const passedBill = buildLinkedBill(
    [
      { slug: 'p1', date: '1990-06-12', stages: [BillStage.FIRST_READING] },
      { slug: 'p2', date: '1990-11-09', stages: [BillStage.THIRD_READING] },
    ],
    'https://example.test/passed',
    [buildAct('MRHA1990', 'Maintenance of Religious Harmony Act 1990', true)]
  )
  const lapsedPage: ReportBillData = {
    ...lapsedBill,
    report_part: null,
    passed_bill: passedBill,
    lapsed_bills: [],
  }
  const passedPage: ReportBillData = {
    ...passedBill,
    report_part: null,
    passed_bill: null,
    lapsed_bills: [lapsedBill],
  }

  function describeRows(bill: ReportBillData): (string | null)[] {
    return getBillTimelineRows(bill).map((row) => {
      if ('lapsedBillIndex' in row) return 'Lapsed'
      return 'reportSlug' in row ? row.reportSlug : null
    })
  }

  it('lists its rows, then Lapsed, then the Bill that passed, on both pages', () => {
    const expected = ['l1', 'l2', 'Lapsed', 'p1', 'p2']
    expect(describeRows(lapsedPage)).toEqual(expected)
    expect(describeRows(passedPage)).toEqual(expected)
  })

  it('keeps each Bill text link on its own first reading', () => {
    expect(
      getBillTimelineRows(passedPage).flatMap((row) =>
        'billTextUrl' in row && row.billTextUrl !== null
          ? [[row.reportSlug, row.billTextUrl]]
          : []
      )
    ).toEqual([
      ['l1', 'https://example.test/lapsed'],
      ['p1', 'https://example.test/passed'],
    ])
  })

  it('ends on the Act of the Bill that passed, whichever page is open', () => {
    expect(findTimelineAct(getTimelineBill(lapsedPage))?.sso_code).toBe(
      'MRHA1990'
    )
    expect(findTimelineAct(getTimelineBill(passedPage))?.sso_code).toBe(
      'MRHA1990'
    )
  })

  it('shows the Timeline on a lapsed Bill with one report and no first reading stored', () => {
    const lone: ReportBillData = {
      ...buildLinkedBill(
        [{ slug: 'l1', date: '1986-03-10', stages: [] }],
        'https://example.test/lapsed'
      ),
      report_part: null,
      passed_bill: passedBill,
      lapsed_bills: [],
    }
    expect(isTimelineShown(lone)).toBe(true)
    expect(getBillTimelineRows(lone)[0]).toMatchObject({ label: 'Debate' })
  })

  it('shows the Timeline on a Bill that passed, with no other reason to', () => {
    const bare: ReportBillData = {
      ...buildBill([]),
      lapsed_bills: [lapsedBill],
    }
    expect(isTimelineShown(bare)).toBe(true)
  })

  it('reads an answer cached before the lapsed Bill fields as a Bill with none', () => {
    const cached = { ...buildBill([]), ...passedBill, acts: [] }
    Reflect.deleteProperty(cached, 'passed_bill')
    Reflect.deleteProperty(cached, 'lapsed_bills')
    expect(describeRows(cached)).toEqual(['p1', 'p2'])
    expect(
      isTimelineShown({ ...cached, reports: [], bill_text_url: null })
    ).toBe(false)
  })
})
