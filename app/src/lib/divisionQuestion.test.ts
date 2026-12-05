import { ReportType } from '@/constants/reports/enums'
import { isDivisionOnBill } from '@/lib/divisionQuestion'
import { describe, expect, it } from 'vitest'

describe('isDivisionOnBill', () => {
  it('counts every division in a Bill report, whatever its question', () => {
    expect(
      isDivisionOnBill(
        ReportType.BILL,
        'Question put, "That the words proposed to be left out, be left out."'
      )
    ).toBe(true)
  })

  it('counts a Bill reading the record files under a motion', () => {
    expect(
      isDivisionOnBill(
        ReportType.MOTION,
        'Question put, "That the Bill be now read a Second time."'
      )
    ).toBe(true)
  })

  it('leaves a motion that quotes what it decides', () => {
    expect(
      isDivisionOnBill(
        ReportType.MOTION,
        'Question put, "That this House calls on the Government to review the process by which electoral boundaries are determined."'
      )
    ).toBe(false)
  })

  it('leaves a division with no report', () => {
    expect(isDivisionOnBill(null, 'Question put.')).toBe(false)
  })
})
