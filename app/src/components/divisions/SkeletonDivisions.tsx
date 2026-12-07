import type { FormFilterDivisionsValues } from '@/components/divisions/FormFilterDivisions'
import { FormFilterDivisions } from '@/components/divisions/FormFilterDivisions'
import { SkeletonReportRows } from '@/components/reports/SkeletonReportRows'
import { Skeleton } from '@/components/ui/skeleton'

interface SkeletonDivisionsProps {
  values: FormFilterDivisionsValues
  onChange: (values: FormFilterDivisionsValues) => void
}

export function SkeletonDivisions({
  values,
  onChange,
}: SkeletonDivisionsProps) {
  return (
    <div className="space-y-6">
      <FormFilterDivisions
        values={values}
        parliaments={[]}
        reportTypes={[]}
        onChange={onChange}
      />
      <div className="space-y-8">
        <div className="space-y-2">
          <Skeleton className="h-7 w-32" />
          <SkeletonReportRows hasTypeBadge={false} />
        </div>
      </div>
    </div>
  )
}
