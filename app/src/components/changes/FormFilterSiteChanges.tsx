import { TabsList, TabsTrigger } from '@/components/ui/tabs'
import { SITE_CHANGES } from '@/constants/changes/constants'
import { SiteChangeTierFilterValue } from '@/constants/changes/enums'
import { SITE_CHANGE_TIER_FILTER_LABELS } from '@/constants/changes/labels'
import { NUMBER_LOCALE } from '@/constants/constants'
import { filterSiteChanges } from '@/lib/siteChanges'

export function FormFilterSiteChanges() {
  return (
    <TabsList
      variant="line"
      className="mr-auto flex-wrap group-data-[orientation=horizontal]/tabs:h-auto"
    >
      {Object.values(SiteChangeTierFilterValue).map((tier) => (
        <TabsTrigger key={tier} value={tier}>
          {SITE_CHANGE_TIER_FILTER_LABELS[tier]}
          <span className="font-normal tabular-nums">
            {filterSiteChanges(SITE_CHANGES, tier).length.toLocaleString(
              NUMBER_LOCALE
            )}
          </span>
        </TabsTrigger>
      ))}
    </TabsList>
  )
}
