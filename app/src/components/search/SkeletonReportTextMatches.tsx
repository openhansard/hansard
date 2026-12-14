import { SkeletonReportsBySitting } from '@/components/reports/SkeletonReportsBySitting'
import { SkeletonSearchCountLine } from '@/components/search/SkeletonSearchCountLine'
import { Skeleton } from '@/components/ui/skeleton'
import { SearchSort } from '@/constants/search/enums'
import { cn } from '@/lib/utils'
import type { ReactNode } from 'react'

const RELEVANCE_LINE_WIDTHS = ['w-4/5', 'w-2/3', 'w-3/4', 'w-3/5', 'w-2/3']

interface SkeletonReportTextMatchesProps {
  sort: SearchSort
  hasCountLine: boolean
  hasWordFormsNote: boolean
  exactWord: string | undefined
  pluralNoun?: string
  sortControl?: ReactNode
}

export function SkeletonReportTextMatches({
  sort,
  hasCountLine,
  hasWordFormsNote,
  exactWord,
  pluralNoun,
  sortControl,
}: SkeletonReportTextMatchesProps) {
  const lines =
    sort === SearchSort.RELEVANCE ? (
      <div aria-busy="true" className="space-y-2 pl-5">
        {RELEVANCE_LINE_WIDTHS.map((lineWidth, lineIndex) => (
          <Skeleton key={lineIndex} className={cn('h-5', lineWidth)} />
        ))}
      </div>
    ) : (
      <SkeletonReportsBySitting />
    )
  if (!hasCountLine) return lines
  return (
    <div className="space-y-4">
      <SkeletonSearchCountLine
        hasWordFormsNote={hasWordFormsNote}
        exactWord={exactWord}
        pluralNoun={pluralNoun}
        sortControl={sortControl}
      />
      {lines}
    </div>
  )
}
