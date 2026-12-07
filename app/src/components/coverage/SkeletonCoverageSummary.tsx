import { TextCoverageSummary } from '@/components/coverage/TextCoverageSummary'
import { SkeletonInline } from '@/components/layout/SkeletonInline'

export function SkeletonCoverageSummary() {
  return (
    <TextCoverageSummary
      firstSittingDate={<SkeletonInline className="h-4 w-32" />}
      lastSittingDate={<SkeletonInline className="h-4 w-32" />}
    />
  )
}
