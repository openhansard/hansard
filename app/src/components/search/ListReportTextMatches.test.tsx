// @vitest-environment jsdom
import type { ReportTextMatchData } from '@/api/search/getSearchReportMatches'
import { ListReportTextMatches } from '@/components/search/ListReportTextMatches'
import { ListSpeechMatches } from '@/components/search/ListSpeechMatches'
import { TextReportMatchesLink } from '@/components/search/TextReportMatchesLink'
import { ReportType } from '@/constants/reports/enums'
import { SearchSort } from '@/constants/search/enums'
import {
  createMemoryHistory,
  createRootRoute,
  createRoute,
  createRouter,
  Outlet,
  RouterProvider,
} from '@tanstack/react-router'
import type { ReactNode } from 'react'
import { act } from 'react'
import { createRoot, type Root } from 'react-dom/client'
import { afterEach, beforeAll, describe, expect, it } from 'vitest'

let container: HTMLElement
let root: Root

beforeAll(() => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true })
  globalThis.ResizeObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
  }
})

afterEach(() => {
  act(() => root.unmount())
  container.remove()
})

async function renderInRouter(children: ReactNode, address: string) {
  const rootRoute = createRootRoute({ component: Outlet })
  const indexRoute = createRoute({
    getParentRoute: () => rootRoute,
    path: '/search',
    component: () => children,
  })
  const reportRoute = createRoute({
    getParentRoute: () => rootRoute,
    path: '/reports/$reportSlug',
  })
  const router = createRouter({
    routeTree: rootRoute.addChildren([indexRoute, reportRoute]),
    history: createMemoryHistory({ initialEntries: [address] }),
  })
  container = document.createElement('div')
  document.body.append(container)
  root = createRoot(container)
  await act(async () => {
    root.render(<RouterProvider router={router} />)
  })
}

function buildResult(
  overrides: Partial<ReportTextMatchData>
): ReportTextMatchData {
  return {
    report_slug: 'constitution-bill-2022',
    title: 'Constitution Bill',
    report_type: ReportType.BILL,
    sitting_date: '2022-08-02',
    parliament_number: 14,
    is_text_available: true,
    snippet: '',
    division_count: 0,
    reading_label: '',
    speech_ordinal: 41,
    report_links: [],
    ...overrides,
  }
}

function renderList(results: ReportTextMatchData[]) {
  return renderInRouter(
    <ListReportTextMatches
      results={results}
      sort={SearchSort.RELEVANCE}
      hasWords
      exactWord={undefined}
      highlightWords="elected presidency"
      totalCount={results.length}
      isTotalCapped={false}
      sortControl={undefined}
      hasNextPage={false}
      isFetchingNextPage={false}
      isFetchNextPageError={false}
      onLoadMore={() => {}}
    />,
    '/search'
  )
}

describe('ListReportTextMatches', () => {
  it('opens a report at the paragraph with the most found words', async () => {
    await renderList([buildResult({ speech_ordinal: 41 })])
    const link = container.querySelector('a')
    expect(link?.getAttribute('href')).toContain(
      '/reports/constitution-bill-2022'
    )
    expect(link?.getAttribute('href')).toContain('#s41')
  })

  it('opens the report when no paragraph is named', async () => {
    await renderList([buildResult({ speech_ordinal: null })])
    expect(container.querySelector('a')?.getAttribute('href')).not.toContain(
      '#'
    )
  })
})

describe('TextReportMatchesLink', () => {
  it('keeps the words and filters, sets the tab and drops the sort', async () => {
    await renderInRouter(
      <TextReportMatchesLink />,
      '/search?q=elected+presidency&sort=oldest&person=7'
    )
    const href = container.querySelector('a')?.getAttribute('href') ?? ''
    const params = new URL(href, 'http://localhost').searchParams
    expect(params.get('tab')).toBe('reports')
    expect(params.get('q')).toBe('elected presidency')
    expect(params.get('person')).toBe('7')
    expect(params.has('sort')).toBe(false)
  })
})

describe('ListSpeechMatches empty state', () => {
  function renderEmpty(hasWords: boolean, emptyAction: ReactNode) {
    return renderInRouter(
      <ListSpeechMatches
        results={[]}
        searchRequest={{ q: 'a b' }}
        hasWords={hasWords}
        exactWord={undefined}
        highlightWords={undefined}
        totalCount={0}
        isTotalCapped={false}
        sortControl={undefined}
        emptyAction={emptyAction}
      />,
      '/search?q=a+b'
    )
  }

  it('shows the link when words were searched', async () => {
    await renderEmpty(true, <TextReportMatchesLink />)
    expect(container.querySelector('a')).not.toBeNull()
  })

  it('shows no link when no words were searched', async () => {
    await renderEmpty(false, <TextReportMatchesLink />)
    expect(container.querySelector('a')).toBeNull()
  })
})
