import { TextSiteChange } from '@/components/changes/TextSiteChange'
import {
  TIMELINE_FILLED_MARKER_CLASS_NAME,
  TIMELINE_HOLLOW_MARKER_CLASS_NAME,
  TIMELINE_ITEM_CLASS_NAME,
  TIMELINE_LABEL_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { formatSittingDate } from '@/lib/format'
import { cn } from '@/lib/utils'
import type { SiteChange } from '@/types/changes/interfaces'
import { Link } from '@tanstack/react-router'

// NOTE: the marker sits level with the small date line, not with a body line as on an Act page.
const SITE_CHANGE_ITEM_CLASS_NAME = 'pb-8 [--marker-top:18px]'

interface RowSiteChangeProps {
  change: SiteChange
}

export function RowSiteChange({ change }: RowSiteChangeProps) {
  const hasExamples = change.examples.length > 0

  return (
    <li
      className={cn(
        TIMELINE_ITEM_CLASS_NAME,
        hasExamples
          ? TIMELINE_FILLED_MARKER_CLASS_NAME
          : TIMELINE_HOLLOW_MARKER_CLASS_NAME,
        SITE_CHANGE_ITEM_CLASS_NAME
      )}
    >
      <div className="max-w-prose min-w-0 basis-full space-y-2">
        <p className={TIMELINE_LABEL_CLASS_NAME}>
          <span className="tabular-nums">{formatSittingDate(change.date)}</span>
          <span className="ml-3">{change.topic}</span>
        </p>
        <h2 className="font-serif text-xl lg:text-2xl">{change.heading}</h2>
        <p>
          <TextSiteChange text={change.body} />
        </p>
        {hasExamples && (
          <p className="flex flex-wrap gap-x-4 gap-y-1 text-sm">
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
    </li>
  )
}
