import { SkeletonSearchCountLine } from '@/components/search/SkeletonSearchCountLine'
import { Skeleton } from '@/components/ui/skeleton'
import { SPEECH_MATCHES_LIST_CLASS_NAME } from '@/constants/search/constants'
import type { ReactNode } from 'react'

const RESULT_META_BARS = ['h-5 w-28', 'h-5 w-24', 'h-5.5 w-16']

interface SkeletonSearchResultsProps {
  rowCount: number
  snippetCount: number
  hasCountLine: boolean
  hasWordFormsNote: boolean
  exactWord: string | undefined
  pluralNoun?: string
  sortControl?: ReactNode
}

export function SkeletonSearchResults({
  rowCount,
  snippetCount,
  hasCountLine,
  hasWordFormsNote,
  exactWord,
  pluralNoun,
  sortControl,
}: SkeletonSearchResultsProps) {
  const rows = (
    <ol aria-busy="true">
      {Array.from({ length: rowCount }, (_, index) => (
        <li
          key={index}
          className="border-separator space-y-2 border-b py-4 last:border-b-0"
        >
          <Skeleton className="h-6 w-full max-w-md lg:h-7" />
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
            {RESULT_META_BARS.map((metaBar, metaIndex) => (
              <Skeleton key={metaIndex} className={metaBar} />
            ))}
          </div>
          <ul className={SPEECH_MATCHES_LIST_CLASS_NAME}>
            {Array.from({ length: snippetCount }, (_, snippetIndex) => (
              <li key={snippetIndex} className="space-y-1">
                <Skeleton className="h-6 w-48" />
                <div>
                  <Skeleton className="h-5 w-full" />
                  <Skeleton className="h-5 w-2/3" />
                </div>
              </li>
            ))}
          </ul>
        </li>
      ))}
    </ol>
  )
  if (!hasCountLine) return rows
  return (
    <div className="space-y-4">
      <SkeletonSearchCountLine
        hasWordFormsNote={hasWordFormsNote}
        exactWord={exactWord}
        pluralNoun={pluralNoun}
        sortControl={sortControl}
      />
      {rows}
    </div>
  )
}
