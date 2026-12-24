import { SkeletonReportsBySitting } from '@/components/reports/SkeletonReportsBySitting'
import { SkeletonSearchCountLine } from '@/components/search/SkeletonSearchCountLine'
import { REPORTS_PLURAL_NOUN } from '@/constants/search/constants'
import type { ReactNode } from 'react'

interface SkeletonReportTextMatchesProps {
  sortControl: ReactNode
}

export function SkeletonReportTextMatches({
  sortControl,
}: SkeletonReportTextMatchesProps) {
  return (
    <div className="space-y-4">
      <SkeletonSearchCountLine
        hasWordFormsNote={false}
        exactWord={undefined}
        pluralNoun={REPORTS_PLURAL_NOUN}
        sortControl={sortControl}
      />
      <SkeletonReportsBySitting />
    </div>
  )
}
