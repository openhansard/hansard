import {
  canOfferReportMatchesLink,
  canOpenReportMatchesForEmptySpeechList,
} from '@/lib/reportMatchesLink'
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

describe('canOpenReportMatchesForEmptySpeechList', () => {
  const emptyFirstSearch = {
    words: 'East-West Line axle bearing',
    hasConstituency: false,
    hasTab: false,
    hasSort: false,
    canSearchReports: true,
    isSpeechListEmpty: true,
    hasReportMatchRows: true,
  }

  it('opens Report matches when the first speech list is empty', () => {
    expect(canOpenReportMatchesForEmptySpeechList(emptyFirstSearch)).toBe(true)
  })

  it('keeps Paragraph matches while it has rows', () => {
    expect(
      canOpenReportMatchesForEmptySpeechList({
        ...emptyFirstSearch,
        isSpeechListEmpty: false,
      })
    ).toBe(false)
  })

  it('keeps the empty speech list when Report matches has no rows', () => {
    expect(
      canOpenReportMatchesForEmptySpeechList({
        ...emptyFirstSearch,
        hasReportMatchRows: false,
      })
    ).toBe(false)
  })

  it('keeps the tab or sort the reader chose', () => {
    expect(
      canOpenReportMatchesForEmptySpeechList({
        ...emptyFirstSearch,
        hasTab: true,
      })
    ).toBe(false)
    expect(
      canOpenReportMatchesForEmptySpeechList({
        ...emptyFirstSearch,
        hasSort: true,
      })
    ).toBe(false)
  })

  it('follows the link rule on words and seats', () => {
    expect(
      canOpenReportMatchesForEmptySpeechList({
        ...emptyFirstSearch,
        words: 'hawker',
      })
    ).toBe(false)
    expect(
      canOpenReportMatchesForEmptySpeechList({
        ...emptyFirstSearch,
        hasConstituency: true,
      })
    ).toBe(false)
  })

  it('needs the Report matches tab', () => {
    expect(
      canOpenReportMatchesForEmptySpeechList({
        ...emptyFirstSearch,
        canSearchReports: false,
      })
    ).toBe(false)
  })
})
