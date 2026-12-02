import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { SkeletonPersonRecord } from '@/components/people/SkeletonPersonRecord'

export function SkeletonMinistry() {
  return (
    <div className="space-y-8">
      <SkeletonPageHeader hasDescription={false} />
      <SkeletonPersonRecord />
    </div>
  )
}
