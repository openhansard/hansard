import AxeBuilder from '@axe-core/playwright'
import { expect, test, type Page } from '@playwright/test'

const WCAG_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']

const LIVE_PAGES = [
  { name: 'home', path: '/' },
  { name: 'report', path: '/reports/written-answer-16079' },
  { name: 'search', path: '/search?q=heat+stress' },
  { name: 'sitting', path: '/sittings/2026-11-04' },
  { name: 'sittings index', path: '/sittings' },
  { name: 'person', path: '/people/255-gan-kim-yong' },
  { name: 'people index', path: '/people' },
  { name: 'act', path: '/acts/AA2004' },
  { name: 'acts index', path: '/acts' },
  { name: 'ministry', path: '/ministries/health' },
  { name: 'ministries index', path: '/ministries' },
  { name: 'organisations', path: '/organisations' },
  { name: 'divisions', path: '/divisions' },
  { name: 'seats', path: '/seats' },
  { name: 'about', path: '/about' },
  { name: 'coverage', path: '/about/coverage' },
  { name: 'changes', path: '/about/changes' },
  { name: 'how parliament works', path: '/about/how-parliament-works' },
  { name: 'policies', path: '/about/policies' },
  { name: 'ai assistants', path: '/about/ai-assistants' },
  { name: 'palette', path: '/about/palette' },
  { name: 'researchers', path: '/researchers' },
  { name: 'support', path: '/support' },
]

// Royce accepted office chart bars under the 24 px target, because a wider bar
// would show the wrong dates (docs/sgds-tokens.md, Control heights).
function isOfficeChartBarTarget(ruleId: string, html: string) {
  return ruleId === 'target-size' && html.includes('before:bg-chart-bar')
}

let page: Page
const consoleErrors: string[] = []

test.beforeAll(async ({ browser, baseURL }) => {
  const context = await browser.newContext({ baseURL })
  page = await context.newPage()
  page.on('console', (message) => {
    if (message.type() === 'error') consoleErrors.push(message.text())
  })
  page.on('pageerror', (error) => consoleErrors.push(error.message))
})

test.afterAll(async () => {
  await page.close()
})

for (const livePage of LIVE_PAGES) {
  test(`${livePage.name} draws a heading, logs no errors and passes axe`, async () => {
    consoleErrors.length = 0
    await page.goto(livePage.path)
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible()
    await page.waitForLoadState('networkidle')
    expect(consoleErrors).toEqual([])

    const { violations } = await new AxeBuilder({ page })
      .withTags(WCAG_TAGS)
      .analyze()
    expect(
      violations
        .map(({ id, nodes }) => ({
          id,
          targets: nodes
            .filter((node) => !isOfficeChartBarTarget(id, node.html))
            .map((node) => node.target),
        }))
        .filter(({ targets }) => targets.length > 0)
    ).toEqual([])
  })
}
