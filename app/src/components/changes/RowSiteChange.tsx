import { TextSiteChange } from '@/components/changes/TextSiteChange'
import { ItemDated } from '@/components/layout/ItemDated'
import { SiteChangeTier } from '@/constants/changes/enums'
import { SITE_CHANGE_TIER_LABELS } from '@/constants/changes/labels'
import {
  TIMELINE_DATED_FILLED_MARKER_CLASS_NAME,
  TIMELINE_DATED_GREY_MARKER_CLASS_NAME,
  TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { formatSittingDate } from '@/lib/format'
import { cn } from '@/lib/utils'
import type { SiteChange } from '@/types/changes/interfaces'
import { Link } from '@tanstack/react-router'

const TIER_MARKER_CLASS_NAMES: Record<SiteChangeTier, string> = {
  [SiteChangeTier.MAJOR]: TIMELINE_DATED_FILLED_MARKER_CLASS_NAME,
  [SiteChangeTier.MINOR]: TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME,
  [SiteChangeTier.PATCH]: TIMELINE_DATED_GREY_MARKER_CLASS_NAME,
}

// NOTE: from lg a major heading is a taller line than the date beside it, so the marker drops to the heading's middle.
const TIER_ITEM_CLASS_NAMES: Record<SiteChangeTier, string> = {
  [SiteChangeTier.MAJOR]: 'items-baseline gap-y-1 pb-8 lg:[--marker-top:24px]',
  [SiteChangeTier.MINOR]: 'items-baseline gap-y-1 pb-6',
  [SiteChangeTier.PATCH]: 'items-baseline pb-4',
}

interface RowSiteChangeProps {
  change: SiteChange
  isTierShown: boolean
}

export function RowSiteChange({ change, isTierShown }: RowSiteChangeProps) {
  return (
    <ItemDated
      markerClassName={TIER_MARKER_CLASS_NAMES[change.tier]}
      className={TIER_ITEM_CLASS_NAMES[change.tier]}
      date={formatSittingDate(change.date)}
      caption={isTierShown && SITE_CHANGE_TIER_LABELS[change.tier]}
    >
      <BodySiteChange change={change} />
    </ItemDated>
  )
}

// NOTE: a patch is one sentence, so it shows no heading.
function BodySiteChange({ change }: { change: SiteChange }) {
  if (change.tier === SiteChangeTier.PATCH) {
    return (
      <p className="max-w-prose min-w-0">
        <TextSiteChange text={change.body} />
      </p>
    )
  }

  const isMajor = change.tier === SiteChangeTier.MAJOR

  return (
    <div
      className={cn('max-w-prose min-w-0 basis-full', isMajor && 'space-y-2')}
    >
      <h2
        className={cn(
          isMajor ? 'font-serif text-xl lg:text-2xl' : 'font-semibold'
        )}
      >
        {change.heading}
      </h2>
      <p>
        <TextSiteChange text={change.body} />
      </p>
      {change.examples.length > 0 && (
        <p className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-sm">
          {change.examples.map((example) => (
            <Link
              key={example.label}
              {...example.options}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              {example.label}
            </Link>
          ))}
        </p>
      )}
    </div>
  )
}
