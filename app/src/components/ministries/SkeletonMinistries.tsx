import { SkeletonInline } from '@/components/layout/SkeletonInline'
import { Skeleton } from '@/components/ui/skeleton'
import {
  FOLD_CHEVRON_CLASS_NAME,
  FOLD_SUMMARY_CLASS_NAME,
  NOTES_HEADING,
  SECTION_HEADING_ROW_CLASS_NAME,
} from '@/constants/constants'
import {
  MINISTRIES_FOLD_SUMMARY,
  MINISTRIES_HEADING,
  OFFICES_HEADING,
  PORTFOLIOS_HEADING,
} from '@/constants/ministries/constants'
import { cn } from '@/lib/utils'
import { ChevronDown } from 'lucide-react'

// Entry counts of the live index on 7 Dec 2026: 16 ministries, 6 portfolios and 7 offices
const GROUPS = [
  { heading: MINISTRIES_HEADING, entryCount: 16 },
  { heading: PORTFOLIOS_HEADING, entryCount: 6 },
  { heading: OFFICES_HEADING, entryCount: 7 },
]
const NOTE_COUNT = 3

const GROUP_HEADING_CLASS_NAME = 'font-serif text-lg lg:text-xl'

export function SkeletonMinistries() {
  return (
    <div className="space-y-6">
      {GROUPS.map(({ heading, entryCount }) => (
        <div key={heading} className="space-y-2">
          <div className="flex items-center gap-2">
            <h2 className={cn('min-w-0', GROUP_HEADING_CLASS_NAME)}>
              {heading} (<SkeletonInline className="h-4 w-6" />)
            </h2>
          </div>
          <div className="gap-x-8 sm:columns-2 lg:columns-3">
            {Array.from({ length: entryCount }, (_, entryIndex) => (
              <div key={entryIndex} className="break-inside-avoid pb-2">
                <Skeleton className="h-6 w-full max-w-xs" />
                <Skeleton className="h-4 w-2/3 max-w-xs" />
              </div>
            ))}
          </div>
        </div>
      ))}
      <div className="border-separator border-t pt-3">
        <div
          className={cn(
            FOLD_SUMMARY_CLASS_NAME,
            'w-fit cursor-default text-sm'
          )}
        >
          {MINISTRIES_FOLD_SUMMARY} (<SkeletonInline className="h-3.5 w-6" />)
          <ChevronDown aria-hidden="true" className={FOLD_CHEVRON_CLASS_NAME} />
        </div>
      </div>
      <div className="space-y-4">
        <div className={SECTION_HEADING_ROW_CLASS_NAME}>
          <h2 className={GROUP_HEADING_CLASS_NAME}>{NOTES_HEADING}</h2>
        </div>
        <div className="max-w-prose space-y-3 pl-5">
          {Array.from({ length: NOTE_COUNT }, (_, noteIndex) => (
            <Skeleton key={noteIndex} className="h-5 w-full" />
          ))}
        </div>
      </div>
    </div>
  )
}
