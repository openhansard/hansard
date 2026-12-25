import { ReportType } from '@/constants/reports/enums'
import { SearchTab } from '@/constants/search/enums'
import { getBillSearch } from '@/lib/billSearch'
import { describe, expect, it } from 'vitest'

describe('getBillSearch', () => {
  it('searches whole Bill reports for the typed words', () => {
    expect(getBillSearch(' Workplace Fairness ')).toEqual({
      q: 'Workplace Fairness',
      tab: SearchTab.REPORTS,
      type: ReportType.BILL,
    })
  })

  it.each(['', '   '])('is undefined for %j', (typedText) => {
    expect(getBillSearch(typedText)).toBeUndefined()
  })
})
