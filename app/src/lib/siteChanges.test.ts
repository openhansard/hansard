import { SITE_CHANGES } from '@/constants/changes/constants'
import {
  SiteChangeTier,
  SiteChangeTierFilterValue,
} from '@/constants/changes/enums'
import { filterSiteChanges } from '@/lib/siteChanges'
import type { SiteChange } from '@/types/changes/interfaces'
import { describe, expect, it } from 'vitest'

function makeChange(heading: string, tier: SiteChangeTier): SiteChange {
  return { date: '2026-12-25', tier, heading, body: 'Body.', examples: [] }
}

const CHANGES = [
  makeChange('A', SiteChangeTier.MAJOR),
  makeChange('B', SiteChangeTier.MINOR),
  makeChange('C', SiteChangeTier.PATCH),
  makeChange('D', SiteChangeTier.MAJOR),
]

describe('filterSiteChanges', () => {
  it('keeps one tier and its order', () => {
    const headings = filterSiteChanges(
      CHANGES,
      SiteChangeTierFilterValue.MAJOR
    ).map((change) => change.heading)

    expect(headings).toEqual(['A', 'D'])
  })

  it('keeps every change under All', () => {
    expect(filterSiteChanges(CHANGES, SiteChangeTierFilterValue.ALL)).toEqual(
      CHANGES
    )
  })
})

describe('SITE_CHANGES', () => {
  it('runs newest first', () => {
    const dates = SITE_CHANGES.map((change) => change.date)

    expect(dates).toEqual([...dates].sort().reverse())
  })

  it('has something under every tier', () => {
    for (const tier of Object.values(SiteChangeTierFilterValue)) {
      expect(filterSiteChanges(SITE_CHANGES, tier)).not.toHaveLength(0)
    }
  })
})
