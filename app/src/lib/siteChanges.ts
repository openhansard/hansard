import { SiteChangeTierFilterValue } from '@/constants/changes/enums'
import type { SiteChange } from '@/types/changes/interfaces'

export function filterSiteChanges(
  changes: SiteChange[],
  tier: SiteChangeTierFilterValue
): SiteChange[] {
  if (tier === SiteChangeTierFilterValue.ALL) return changes
  // NOTE: TypeScript refuses to compare members of two enums, so this compares their values.
  return changes.filter((change) => change.tier.valueOf() === tier.valueOf())
}
