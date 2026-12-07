import { SkeletonInline } from '@/components/layout/SkeletonInline'
import { TextWordFormsNote } from '@/components/search/TextWordFormsNote'
import { Skeleton } from '@/components/ui/skeleton'
import type { ReactNode } from 'react'

const SPEECH_SNIPPET_COUNT = 2

const RESULT_META_BARS = ['h-5 w-28', 'h-5 w-24', 'h-5.5 w-16']

interface SkeletonSearchResultsProps {
  rowCount: number
  hasCountLine: boolean
  hasWordFormsNote: boolean
  exactWord: string | undefined
  hasSnippets: boolean
  pluralNoun?: string
  sortControl?: ReactNode
}

export function SkeletonSearchResults({
  rowCount,
  hasCountLine,
  hasWordFormsNote,
  exactWord,
  hasSnippets,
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
          {hasSnippets && (
            <ul className="border-separator ml-1 space-y-4 border-l-2 pl-4">
              {Array.from(
                { length: SPEECH_SNIPPET_COUNT },
                (_, snippetIndex) => (
                  <li key={snippetIndex} className="space-y-1">
                    <Skeleton className="h-6 w-48" />
                    <div>
                      <Skeleton className="h-5 w-full" />
                      <Skeleton className="h-5 w-2/3" />
                    </div>
                  </li>
                )
              )}
            </ul>
          )}
        </li>
      ))}
    </ol>
  )
  if (!hasCountLine) return rows
  return (
    <div className="space-y-4">
      <div className="space-y-2">
        <div className="flex flex-col items-start gap-2">
          <p className="text-muted-foreground text-sm">
            <SkeletonInline className="h-3.5 w-10" /> {pluralNoun}
          </p>
          {sortControl}
        </div>
        {hasWordFormsNote && (
          <div className="invisible" aria-hidden="true">
            <TextWordFormsNote exactWord={exactWord} />
          </div>
        )}
      </div>
      {rows}
    </div>
  )
}
