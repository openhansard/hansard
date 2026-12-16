import { canOfferReportMatchesLink } from '@/lib/reportMatchesLink'
import { describe, expect, it } from 'vitest'

describe('canOfferReportMatchesLink', () => {
  it('offers the link for two or more words', () => {
    expect(
      canOfferReportMatchesLink(
        'Constitution Amendment Bill elected presidency division',
        false
      )
    ).toBe(true)
    expect(canOfferReportMatchesLink('hawker rent', false)).toBe(true)
    expect(canOfferReportMatchesLink('"hawker rent"', false)).toBe(true)
  })

  it('does not offer the link for one word', () => {
    expect(canOfferReportMatchesLink('hawker', false)).toBe(false)
    expect(canOfferReportMatchesLink('"hawker"', false)).toBe(false)
  })

  it('does not count stop words', () => {
    expect(canOfferReportMatchesLink('the hawker of', false)).toBe(false)
  })

  it('does not count excluded words', () => {
    expect(canOfferReportMatchesLink('hawker -rent', false)).toBe(false)
  })

  it('does not offer the link with a seat filter', () => {
    expect(canOfferReportMatchesLink('hawker rent', true)).toBe(false)
  })
})
