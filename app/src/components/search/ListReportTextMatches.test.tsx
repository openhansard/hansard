// @vitest-environment jsdom
import type { ReportTextMatchData } from '@/api/search/getSearchReportMatches'
import { ListReportTextMatches } from '@/components/search/ListReportTextMatches'
import { ListSpeechMatches } from '@/components/search/ListSpeechMatches'
import { TextReportMatchesLink } from '@/components/search/TextReportMatchesLink'
import { TEXT_NOT_IN_ARCHIVE_LABEL } from '@/constants/constants'
import { ReportType } from '@/constants/reports/enums'
import { REPORT_MATCHES_EMPTY_WORDS_DESCRIPTION } from '@/constants/search/constants'
import type { AbsentWordsNotice } from '@/lib/spellingNotice'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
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
    subtitle: '',
    report_type: ReportType.BILL,
    sitting_date: '2022-08-02',
    parliament_number: 14,
    is_text_available: true,
    snippet: '',
    division_count: 0,
    reading_label: '',
    speech_ordinal: 41,
    speaker_label: 'Mr Lee Hsien Loong',
    speech_snippet:
      'The <mark>elected</mark> <mark>Presidency</mark> has two roles.',
    report_links: [],
    ...overrides,
  }
}

function renderList(results: ReportTextMatchData[], hasWords = true) {
  return renderInRouter(
    <ListReportTextMatches
      results={results}
      hasWords={hasWords}
      hasWordFormsNote={hasWords}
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

  it('quotes the paragraph under its speaker, with the words marked', async () => {
    await renderList([buildResult({})])
    const quotes = container.querySelectorAll('ul > li')
    expect(quotes).toHaveLength(1)
    expect(quotes[0].textContent).toBe(
      'Mr Lee Hsien LoongThe elected Presidency has two roles.'
    )
    expect(
      Array.from(quotes[0].querySelectorAll('mark'), (mark) => mark.textContent)
    ).toEqual(['elected', 'Presidency'])
    expect(quotes[0].querySelector('a')?.getAttribute('href')).toContain('#s41')
  })

  it('opens the report and quotes nothing when only the title matched', async () => {
    await renderList([
      buildResult({
        speech_ordinal: null,
        speaker_label: '',
        speech_snippet: '',
      }),
    ])
    expect(container.querySelector('a')?.getAttribute('href')).not.toContain(
      '#'
    )
    expect(container.querySelector('ul')).toBeNull()
  })

  it('says when the archive lacks the text of a report found by its title', async () => {
    await renderList([
      buildResult({
        is_text_available: false,
        speech_ordinal: null,
        speaker_label: '',
        speech_snippet: '',
      }),
    ])
    expect(container.textContent).toContain(TEXT_NOT_IN_ARCHIVE_LABEL)
  })

  it('shows the printed subtitle beside the title, outside the link', async () => {
    await renderList([buildResult({ subtitle: '(Deferred)' })])
    expect(container.querySelector('h3')?.textContent).toBe('Constitution Bill')
    expect(container.textContent).toContain('(Deferred)')
  })

  it('shows both the subtitle and the reading when no words were searched', async () => {
    await renderList(
      [
        buildResult({
          subtitle: '(Deferred)',
          reading_label: 'Second reading',
          speech_ordinal: null,
          speaker_label: '',
          speech_snippet: '',
        }),
      ],
      false
    )
    const text = container.textContent ?? ''
    expect(text).toContain('Constitution Bill(Deferred)Second reading')
  })

  it('groups the reports by sitting when no words were searched', async () => {
    await renderList(
      [
        buildResult({
          speech_ordinal: null,
          speaker_label: '',
          speech_snippet: '',
        }),
      ],
      false
    )
    expect(container.querySelector('h3')?.textContent).toContain(
      '2 August 2022'
    )
  })
})

describe('ListReportTextMatches empty state', () => {
  function renderEmpty(absentWordsNotice?: AbsentWordsNotice) {
    return renderInRouter(
      <ListReportTextMatches
        results={[]}
        hasWords
        hasWordFormsNote
        exactWord={undefined}
        absentWordsNotice={absentWordsNotice}
        highlightWords="happyness"
        totalCount={0}
        isTotalCapped={false}
        sortControl={undefined}
        hasNextPage={false}
        isFetchingNextPage={false}
        isFetchNextPageError={false}
        onLoadMore={() => {}}
      />,
      '/search?q=happyness&tab=reports'
    )
  }

  it('names a word no report holds and links its suggestion on the same tab', async () => {
    await renderEmpty({
      absentPhrase: '"happyness"',
      suggestion: { linkLabel: 'Search "happiness"', linkWords: 'happiness' },
    })
    expect(container.textContent).toContain('No report contains "happyness"')
    expect(container.textContent).not.toContain(
      REPORT_MATCHES_EMPTY_WORDS_DESCRIPTION
    )
    const href = container.querySelector('a')?.getAttribute('href') ?? ''
    const params = new URL(href, 'http://localhost').searchParams
    expect(params.get('q')).toBe('happiness')
    expect(params.get('tab')).toBe('reports')
  })

  it('keeps its general words when every word is in a report', async () => {
    await renderEmpty()
    expect(container.textContent).toContain(
      REPORT_MATCHES_EMPTY_WORDS_DESCRIPTION
    )
    expect(container.querySelector('a')).toBeNull()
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
        hasWordFormsNote={hasWords}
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

describe('ListSpeechMatches report row', () => {
  it('shows the printed subtitle beside the title', async () => {
    await renderInRouter(
      <QueryClientProvider client={new QueryClient()}>
        <ListSpeechMatches
          results={[
            {
              report_slug: 'budget-2914',
              title: 'Committee of Supply – Head T',
              subtitle: '(Ministry of National Development)',
              report_type: ReportType.BUDGET,
              sitting_date: '2026-03-04',
              parliament_number: 15,
              ordinal: 3,
              speaker_label: 'Mr Lee Hsien Loong',
              kind: null,
              person_id: null,
              person_slug: '',
              person_name: '',
              snippet: 'BTO flats.',
              anchor: '',
              report_match_count: 1,
              division_count: 0,
              reading_label: '',
              report_links: [],
            },
          ]}
          searchRequest={{ q: 'flats' }}
          hasWords
          hasWordFormsNote
          exactWord={undefined}
          highlightWords="flats"
          totalCount={1}
          isTotalCapped={false}
          sortControl={undefined}
        />
      </QueryClientProvider>,
      '/search?q=flats'
    )
    expect(container.textContent).toContain(
      '(Ministry of National Development)'
    )
  })
})
