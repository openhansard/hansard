import {
  formatCoverageDate,
  getCoverageSummaryParagraphs,
} from '@/lib/coverageSummary'
import { describe, expect, it } from 'vitest'

const FIGURES = {
  firstSittingDate: '1955-04-22',
  lastSittingDate: '2026-11-04',
  reportCount: 46963,
  sittingCount: 1760,
  paragraphCount: 1119813,
  personCount: 573,
}

describe('formatCoverageDate', () => {
  it.each([
    ['en', '1959-08-01', '1 August 1959'],
    ['ms', '1959-08-01', '1 Ogos 1959'],
    ['ms', '2026-03-09', '9 Mac 2026'],
    ['zh', '1955-04-22', '1955年4月22日'],
    ['ta', '1955-04-22', '22 ஏப்ரல் 1955'],
    ['ta', '2026-11-04', '4 நவம்பர் 2026'],
  ] as const)('prints %s %s as %s', (language, sittingDate, expected) => {
    expect(formatCoverageDate(sittingDate, language)).toBe(expected)
  })
})

describe('getCoverageSummaryParagraphs', () => {
  const paragraphs = getCoverageSummaryParagraphs(FIGURES)

  it("follows Parliament's order of the four languages", () => {
    expect(paragraphs.map((paragraph) => paragraph.language)).toEqual([
      'en',
      'ms',
      'zh',
      'ta',
    ])
  })

  it('fills the English with the dates and counts', () => {
    expect(paragraphs[0].text).toBe(
      "The archive covers debates of the Legislative Assembly and Parliament from 22 April 1955 to 4 November 2026, with 46,963 reports from 1,760 sittings, 1,119,813 paragraphs and 573 people. It copies text from Parliament's Official Report."
    )
  })

  it('fills every slot in every language', () => {
    for (const paragraph of paragraphs) {
      expect(paragraph.text).not.toMatch(/[{}]/)
      expect(paragraph.text).toContain('46,963')
      expect(paragraph.text).toContain('1,119,813')
      expect(paragraph.text).toContain(
        formatCoverageDate(FIGURES.lastSittingDate, paragraph.language)
      )
    }
  })
})
