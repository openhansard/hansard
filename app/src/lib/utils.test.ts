import { ApiError } from '@/api/client'
import { DatePrecision } from '@/constants/people/enums'
import {
  getFootnoteRefId,
  getMembershipListKey,
  getMembershipToPartyNote,
  groupFootnoteFactsBySource,
  isActCodeMatch,
  isDateInRange,
  isFailedImportError,
  isIsoDate,
  isSearchBusyError,
  isSearchRateLimitedError,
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

describe('getMembershipListKey', () => {
  function buildTermMembership(electionYear: number) {
    return {
      parliament_number: 0,
      legislative_assembly_election_year: electionYear,
      is_member: true,
      party: 'PAP',
    }
  }

  it('gives three terms of one party three keys', () => {
    const keys = [1955, 1959, 1963].map((electionYear) =>
      getMembershipListKey(buildTermMembership(electionYear))
    )

    expect(new Set(keys).size).toBe(3)
  })

  it('tells a member from a head of state of the same term', () => {
    expect(getMembershipListKey(buildTermMembership(1955))).not.toBe(
      getMembershipListKey({ ...buildTermMembership(1955), is_member: false })
    )
  })
})

describe('getMembershipToPartyNote with Assembly terms', () => {
  it('gives three term memberships three note numbers', () => {
    const partyAffiliation = {
      party: 'PAP',
      started_on: '1954-11-21',
      started_on_precision: DatePrecision.DAY,
      is_started_on_upper_bound: false,
      event: '',
      source_url: null,
      source_report: null,
    }
    const memberships = [1955, 1959, 1963].map((electionYear) => ({
      electionYear,
      party_affiliations: [partyAffiliation],
    }))

    const notes = [...getMembershipToPartyNote(memberships).values()]

    expect(notes.map((note) => note.number)).toEqual([1, 2, 3])
  })
})

describe('isSearchRateLimitedError', () => {
  const makeError = (errorCode: string) =>
    new ApiError(429, { detail: { error_code: errorCode } }, new Headers())

  it('is true for the rate limited error code', () => {
    expect(isSearchRateLimitedError(makeError('search.rate_limited'))).toBe(
      true
    )
  })

  it('is false for the busy error code, and the busy check is false for this one', () => {
    expect(isSearchRateLimitedError(makeError('search.busy'))).toBe(false)
    expect(isSearchBusyError(makeError('search.rate_limited'))).toBe(false)
  })

  it('is false for an error that is not an ApiError', () => {
    expect(isSearchRateLimitedError(new Error('search.rate_limited'))).toBe(
      false
    )
    expect(isSearchRateLimitedError(null)).toBe(false)
  })
})

describe('isActCodeMatch', () => {
  it('matches the full code regardless of case or surrounding spaces', () => {
    expect(isActCodeMatch('MDA1973', 'MDA1973')).toBe(true)
    expect(isActCodeMatch(' mda1973 ', 'MDA1973')).toBe(true)
  })

  it('matches the leading code letters', () => {
    expect(isActCodeMatch('MDA', 'MDA1973')).toBe(true)
    expect(isActCodeMatch('mda', 'MDA1973')).toBe(true)
  })

  it('does not match empty text, a partial prefix, or a different year', () => {
    expect(isActCodeMatch('', 'MDA1973')).toBe(false)
    expect(isActCodeMatch('   ', 'MDA1973')).toBe(false)
    expect(isActCodeMatch('MD', 'MDA1973')).toBe(false)
    expect(isActCodeMatch('MDA1974', 'MDA1973')).toBe(false)
  })
})

describe('isIsoDate', () => {
  it('accepts valid YYYY-MM-DD calendar dates', () => {
    expect(isIsoDate('2026-12-10')).toBe(true)
    expect(isIsoDate('2024-02-29')).toBe(true)
  })

  it('rejects non-dates and impossible calendar dates', () => {
    expect(isIsoDate('abc')).toBe(false)
    expect(isIsoDate('2026-2-9')).toBe(false)
    expect(isIsoDate('2023-02-29')).toBe(false)
    expect(isIsoDate('2026-13-01')).toBe(false)
    expect(isIsoDate('2026-04-31')).toBe(false)
  })
})

describe('isFailedImportError', () => {
  it.each([
    'Failed to fetch dynamically imported module: https://openhansard.sg/assets/people._personSlug-Pdtmv3sQ.js',
    'error loading dynamically imported module: https://openhansard.sg/assets/people._personSlug-Pdtmv3sQ.js',
    'Importing a module script failed.',
  ])('spots a missing code file in %s', (message) => {
    expect(isFailedImportError(new TypeError(message))).toBe(true)
  })

  it('leaves a failed API request to the retry in place', () => {
    expect(isFailedImportError(new TypeError('Failed to fetch'))).toBe(false)
    expect(isFailedImportError(new ApiError(503, {}, new Headers()))).toBe(
      false
    )
  })
})
