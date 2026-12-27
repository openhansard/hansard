import { NAV_ITEMS } from '@/constants/layout/constants'
import { isPathWithin } from '@/lib/navigationPath'
import { describe, expect, it } from 'vitest'

function findMenuLabels(pathname: string): string[] {
  return NAV_ITEMS.filter(({ pathsUnder }) =>
    isPathWithin(pathname, pathsUnder)
  ).map(({ label }) => label)
}

describe('isPathWithin', () => {
  it.each([
    ['/divisions', 'Sittings'],
    ['/budgets', 'Sittings'],
    ['/budgets/2026/head-v', 'Sittings'],
    ['/reports/bill-817', 'Sittings'],
    ['/ministries', 'People'],
    ['/ministries/education', 'People'],
    ['/organisations', 'People'],
    ['/seats/15', 'People'],
    ['/support', 'About'],
  ])('puts %s under %s only', (pathname, label) => {
    expect(findMenuLabels(pathname)).toEqual([label])
  })

  it.each(['/', '/search', '/people/255-gan-kim-yong', '/design'])(
    'puts %s under no other item',
    (pathname) => {
      expect(findMenuLabels(pathname)).toEqual([])
    }
  )

  it('matches whole path segments only', () => {
    expect(isPathWithin('/supporters', ['/support'])).toBe(false)
  })
})
