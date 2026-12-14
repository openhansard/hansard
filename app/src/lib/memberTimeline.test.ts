import type { PrintedRangeData } from '@/api/offices/getOffices'
import type { PersonBillReportData } from '@/api/people/getPersonBills'
import { BillReportRole } from '@/constants/bills/enums'
import { AttendanceOfficeSource, OfficeClass } from '@/constants/offices/enums'
import {
  formatPersonBillDates,
  formatPrintedRangeSittingCount,
  getPrintedRangeSittingDates,
} from '@/lib/memberTimeline'
import { describe, expect, it } from 'vitest'

function buildPrintedRange(
  officePrinted: string,
  firstSittingDate: string,
  lastSittingDate: string,
  sittingCount: number
): PrintedRangeData {
  return {
    office_printed: officePrinted,
    office_class: OfficeClass.MINISTER,
    ministries: [],
    lanes: [],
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

function buildBillReport(
  reportSlug: string,
  sittingDate: string,
  parliamentNumber: number
): PersonBillReportData {
  return {
    report_slug: reportSlug,
    sitting_date: sittingDate,
    parliament_number: parliamentNumber,
    role: BillReportRole.READING,
  }
}

const PRIME_MINISTER_RANGE = buildPrintedRange(
  'Prime Minister and Minister for Finance',
  '2004-09-01',
  '2006-02-17',
  45
)

const ONE_SITTING_RANGE = buildPrintedRange(
  'PrimeMinister and Minister for Finance',
  '2006-02-27',
  '2006-02-27',
  1
)

describe('getPrintedRangeSittingDates', () => {
  it('gives one date for a range of one sitting', () => {
    expect(getPrintedRangeSittingDates(ONE_SITTING_RANGE)).toEqual([
      '2006-02-27',
    ])
  })

  it('gives the first and last dates for a longer range', () => {
    expect(getPrintedRangeSittingDates(PRIME_MINISTER_RANGE)).toEqual([
      '2004-09-01',
      '2006-02-17',
    ])
  })
})

describe('formatPrintedRangeSittingCount', () => {
  it('uses the singular for one sitting', () => {
    expect(formatPrintedRangeSittingCount(1)).toBe('1 sitting')
  })

  it('uses the plural and groups thousands', () => {
    expect(formatPrintedRangeSittingCount(1234)).toBe('1,234 sittings')
  })
})

describe('formatPersonBillDates', () => {
  it('gives one date when every report falls on one sitting', () => {
    expect(
      formatPersonBillDates([
        buildBillReport('a', '1990-03-14', 7),
        buildBillReport('b', '1990-03-14', 7),
      ])
    ).toBe('14 March 1990')
  })

  it('gives the first and last report dates as a span', () => {
    expect(
      formatPersonBillDates([
        buildBillReport('a', '1990-03-14', 7),
        buildBillReport('b', '1990-03-16', 7),
      ])
    ).toBe('14 March 1990 to 16 March 1990')
  })
})
