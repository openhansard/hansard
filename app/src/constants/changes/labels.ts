// NOTE: labels sit apart from constants.ts because a script writes that file whole from the entries table.

import {
  SiteChangeTier,
  SiteChangeTierFilterValue,
} from '@/constants/changes/enums'

export const SITE_CHANGE_TIER_LABELS: Record<SiteChangeTier, string> = {
  [SiteChangeTier.MAJOR]: 'Major',
  [SiteChangeTier.MINOR]: 'Minor',
  [SiteChangeTier.PATCH]: 'Patch',
}

export const SITE_CHANGE_TIER_FILTER_LABELS: Record<
  SiteChangeTierFilterValue,
  string
> = {
  ...SITE_CHANGE_TIER_LABELS,
  [SiteChangeTierFilterValue.ALL]: 'All',
}
