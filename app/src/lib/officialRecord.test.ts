import { buildSittingRecordUrl } from '@/lib/officialRecord'
import { describe, expect, it } from 'vitest'

describe('buildSittingRecordUrl', () => {
  it('links a sitting before 10 September 2012 to the older report page', () => {
    expect(buildSittingRecordUrl('1985-03-27')).toBe(
      'https://sprs.parl.gov.sg/search/#/report?sittingdate=27-03-1985'
    )
  })

  it('links the last sitting before the change to the older report page', () => {
    expect(buildSittingRecordUrl('2012-08-13')).toBe(
      'https://sprs.parl.gov.sg/search/#/report?sittingdate=13-08-2012'
    )
  })

  it('links the sitting of 10 September 2012 to the newer report page', () => {
    expect(buildSittingRecordUrl('2012-09-10')).toBe(
      'https://sprs.parl.gov.sg/search/#/fullreport?sittingdate=10-09-2012'
    )
  })

  it('links a recent sitting to the newer report page', () => {
    expect(buildSittingRecordUrl('2026-11-04')).toBe(
      'https://sprs.parl.gov.sg/search/#/fullreport?sittingdate=04-11-2026'
    )
  })
})
