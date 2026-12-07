import {
  getFootnoteRefId,
  groupFootnoteFactsBySource,
  isDateInRange,
} from '@/lib/utils'
import { describe, expect, it } from 'vitest'

describe('groupFootnoteFactsBySource', () => {
  it('puts facts in a row that share a source into one run', () => {
    expect(
      groupFootnoteFactsBySource(
        ['mom.gov.sg', 'mom.gov.sg', 'mom.gov.sg'],
        (source) => source
      )
    ).toEqual([['mom.gov.sg', 'mom.gov.sg', 'mom.gov.sg']])
  })

  it('starts a new run when the source changes, even back to an earlier one', () => {
    expect(
      groupFootnoteFactsBySource(
        ['pmo.gov.sg', 'nas.gov.sg', 'pmo.gov.sg'],
        (source) => source
      )
    ).toEqual([['pmo.gov.sg'], ['nas.gov.sg'], ['pmo.gov.sg']])
  })

  it('returns no runs for no facts', () => {
    expect(groupFootnoteFactsBySource([], (source: string) => source)).toEqual(
      []
    )
  })
})

describe('getFootnoteRefId', () => {
  it('names the one marker of a note', () => {
    expect(getFootnoteRefId('party-note-2')).toBe('party-note-2-ref')
  })

  it('names each marker of a note marked twice by its letter', () => {
    expect(getFootnoteRefId('party-note-2', 'b')).toBe('party-note-2-ref-b')
  })
})

describe('isDateInRange', () => {
  it('includes both edges', () => {
    expect(isDateInRange('1963-10-22', '1963-10-22', '1965-06-16')).toBe(true)
    expect(isDateInRange('1965-06-16', '1963-10-22', '1965-06-16')).toBe(true)
  })

  it('excludes the days either side', () => {
    expect(isDateInRange('1963-10-21', '1963-10-22', '1965-06-16')).toBe(false)
    expect(isDateInRange('1965-06-17', '1963-10-22', '1965-06-16')).toBe(false)
  })

  it('leaves an unset end open', () => {
    expect(isDateInRange('1960-01-01', undefined, '1965-06-16')).toBe(true)
    expect(isDateInRange('1960-01-01', '1959-01-01', undefined)).toBe(true)
    expect(isDateInRange('1960-01-01', undefined, undefined)).toBe(true)
  })
})
