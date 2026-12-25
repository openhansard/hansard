import { AnalyticsEvent } from '@/constants/analytics/enums'
import {
  getCountedPath,
  getLinkEventPath,
  isReturningVisit,
  isSearchResultPath,
} from '@/lib/analytics'
import { describe, expect, it } from 'vitest'

describe('getCountedPath', () => {
  it('keeps s and q the first time a report path is counted', () => {
    expect(getCountedPath('/reports/a-report', '?s=4&q=abc&x=1', false)).toBe(
      '/reports/a-report?s=4&q=abc'
    )
  })

  it('drops s and q once the path has been counted', () => {
    expect(getCountedPath('/reports/a-report', '?s=9&q=def', true)).toBe(
      '/reports/a-report'
    )
  })

  it('leaves other paths without a search string', () => {
    expect(getCountedPath('/search', '?q=housing', false)).toBe('/search')
  })
})

describe('getLinkEventPath', () => {
  it('names a list', () => {
    expect(getLinkEventPath(AnalyticsEvent.MENU_LINK, '/people')).toBe(
      'menu-link/people'
    )
  })

  it('names the section and leaves out the page', () => {
    expect(
      getLinkEventPath(AnalyticsEvent.REPORT_HEADER_LINK, '/acts/ACRAA2004')
    ).toBe('report-header-link/acts')
  })
})

describe('isReturningVisit', () => {
  it('is false on the first visit', () => {
    expect(isReturningVisit(null, 'Sat Nov 07 2026')).toBe(false)
  })

  it('is false on a second visit the same day', () => {
    expect(isReturningVisit('Sat Nov 07 2026', 'Sat Nov 07 2026')).toBe(false)
  })

  it('is true when the last visit was on an earlier day', () => {
    expect(isReturningVisit('Fri Nov 06 2026', 'Sat Nov 07 2026')).toBe(true)
  })
})

describe('isSearchResultPath', () => {
  it('is true for a report', () => {
    expect(isSearchResultPath('/reports/oral-answer-4271')).toBe(true)
  })

  it('is true for a person', () => {
    expect(isSearchResultPath('/people/255-gan-kim-yong')).toBe(true)
  })

  it('is false for the people index and the search page', () => {
    expect(isSearchResultPath('/people')).toBe(false)
    expect(isSearchResultPath('/search')).toBe(false)
  })
})
