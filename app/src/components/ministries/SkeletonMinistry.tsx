import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { SkeletonPersonRecord } from '@/components/people/SkeletonPersonRecord'

export function SkeletonMinistry() {
  return (
    <div className="space-y-8">
      <SkeletonPageHeader descriptionLineCount={0} />
      <SkeletonPersonRecord />
    </div>
  )
}
